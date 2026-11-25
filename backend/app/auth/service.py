"""Authentication business logic: register, login, refresh rotation, logout, sessions."""
import uuid
from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.audit.service import log_event
from app.auth.models import AuthSession
from app.common import ClientInfo, as_utc, utcnow
from app.config import settings
from app.deps import CurrentAuth, unauthorized
from app.rbac import permissions_for
from app.security import (
    create_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    verify_dummy,
    verify_password,
)
from app.users.models import User
from app.users.schemas import MeRead

INVALID_LOGIN = "Invalid email or password"


def to_me(user: User) -> MeRead:
    return MeRead(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        role=user.role,
        created_at=user.created_at,
        permissions=sorted(permissions_for(user.role)),
    )


def _token_payload(user: User, auth_session: AuthSession) -> dict:
    return {
        "access_token": create_access_token(user.id, user.role, str(auth_session.id)),
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60,
        "user": to_me(user),
    }


def revoke_sessions(session: Session, user_id: int, except_id: uuid.UUID | None = None) -> int:
    """Revoke every active session of a user (optionally keeping one). Caller commits."""
    stmt = select(AuthSession).where(
        AuthSession.user_id == user_id, AuthSession.revoked_at == None  # noqa: E711
    )
    count = 0
    for s in session.exec(stmt).all():
        if except_id is not None and s.id == except_id:
            continue
        s.revoked_at = utcnow()
        session.add(s)
        count += 1
    return count


# ---------- register ----------
def register(session: Session, *, full_name: str, email: str, phone: str | None,
             password: str, info: ClientInfo) -> User:
    email = email.strip().lower()
    if session.exec(select(User).where(User.email == email)).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(full_name=full_name, email=email, phone=phone,
                password_hash=hash_password(password), role="USER")
    session.add(user)
    try:
        session.flush()
    except IntegrityError:  # two requests with the same email at once
        session.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    log_event(session, action="register", info=info, actor_id=user.id,
              entity_type="user", entity_id=user.id)
    session.commit()
    session.refresh(user)
    return user


# ---------- login ----------
def login(session: Session, *, email: str, password: str, info: ClientInfo):
    """Returns (token payload, refresh token). Every failure is written to the audit log."""
    email = email.strip().lower()
    user = session.exec(select(User).where(User.email == email)).first()

    if user is None:
        verify_dummy(password)
        log_event(session, action="login_failed", info=info, success=False,
                  details={"email": email, "reason": "unknown_email"})
        session.commit()
        raise unauthorized(INVALID_LOGIN)

    if not verify_password(password, user.password_hash):
        log_event(session, action="login_failed", info=info, actor_id=user.id, success=False,
                  details={"email": email, "reason": "bad_password"})
        session.commit()
        raise unauthorized(INVALID_LOGIN)

    if user.is_banned:
        log_event(session, action="login_failed", info=info, actor_id=user.id, success=False,
                  details={"email": email, "reason": "banned"})
        session.commit()
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is banned")

    refresh_token = new_refresh_token()
    auth_session = AuthSession(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_token),
        ip=info.ip,
        user_agent=info.user_agent,
        expires_at=utcnow() + timedelta(days=settings.refresh_token_expire_days),
    )
    session.add(auth_session)
    user.last_login_at = utcnow()
    session.add(user)
    session.flush()
    log_event(session, action="login", info=info, actor_id=user.id,
              entity_type="user", entity_id=user.id)
    session.commit()
    session.refresh(auth_session)
    return _token_payload(user, auth_session), refresh_token


# ---------- refresh (rotation + reuse detection) ----------
def refresh(session: Session, *, refresh_token: str | None, info: ClientInfo):
    if not refresh_token:
        raise unauthorized("No refresh token")
    token_hash = hash_refresh_token(refresh_token)
    now = utcnow()

    auth_session = session.exec(
        select(AuthSession).where(AuthSession.token_hash == token_hash)
    ).first()

    if auth_session is None:
        # Was this an old (already rotated) token?
        reused = session.exec(
            select(AuthSession).where(AuthSession.prev_token_hash == token_hash)
        ).first()
        if reused is not None:
            rotated_at = as_utc(reused.rotated_at)
            if rotated_at and (now - rotated_at).total_seconds() <= settings.refresh_grace_seconds:
                # Two tabs refreshed at the same moment: not theft. The client retries.
                raise unauthorized("Refresh token was just rotated, retry")
            if reused.revoked_at is None:
                reused.revoked_at = now
                session.add(reused)
            log_event(session, action="refresh_reuse_detected", info=info,
                      actor_id=reused.user_id, entity_type="session", success=False,
                      details={"session_id": str(reused.id)})
            session.commit()
        raise unauthorized("Invalid refresh token")

    if auth_session.revoked_at is not None or as_utc(auth_session.expires_at) < now:
        raise unauthorized("Session expired or revoked")

    user = session.get(User, auth_session.user_id)
    if user is None:
        raise unauthorized("Invalid refresh token")
    if user.is_banned:
        auth_session.revoked_at = now
        session.add(auth_session)
        session.commit()
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is banned")

    new_token = new_refresh_token()
    auth_session.prev_token_hash = token_hash
    auth_session.token_hash = hash_refresh_token(new_token)
    auth_session.rotated_at = now
    auth_session.last_used_at = now
    auth_session.expires_at = now + timedelta(days=settings.refresh_token_expire_days)
    auth_session.ip = info.ip
    auth_session.user_agent = info.user_agent
    session.add(auth_session)
    session.commit()
    session.refresh(auth_session)
    return _token_payload(user, auth_session), new_token


# ---------- logout and sessions ----------
def logout(session: Session, auth: CurrentAuth, info: ClientInfo) -> None:
    auth.session.revoked_at = utcnow()
    session.add(auth.session)
    log_event(session, action="logout", info=info, actor_id=auth.user.id,
              entity_type="user", entity_id=auth.user.id)
    session.commit()


def list_sessions(session: Session, auth: CurrentAuth) -> list[dict]:
    now = utcnow()
    stmt = (
        select(AuthSession)
        .where(AuthSession.user_id == auth.user.id, AuthSession.revoked_at == None)  # noqa: E711
        .order_by(AuthSession.last_used_at.desc())
    )
    result = []
    for s in session.exec(stmt).all():
        if as_utc(s.expires_at) < now:
            continue
        result.append({
            "id": str(s.id), "ip": s.ip, "user_agent": s.user_agent,
            "created_at": s.created_at, "last_used_at": s.last_used_at,
            "is_current": s.id == auth.session.id,
        })
    return result


def revoke_one(session: Session, auth: CurrentAuth, session_id: uuid.UUID, info: ClientInfo) -> None:
    target = session.get(AuthSession, session_id)
    if target is None or target.user_id != auth.user.id:  # someone else's session: 404
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Session not found")
    if target.revoked_at is None:
        target.revoked_at = utcnow()
        session.add(target)
        log_event(session, action="session_revoke", info=info, actor_id=auth.user.id,
                  entity_type="session", details={"session_id": str(session_id)})
        session.commit()


def revoke_others(session: Session, auth: CurrentAuth, info: ClientInfo) -> int:
    count = revoke_sessions(session, auth.user.id, except_id=auth.session.id)
    log_event(session, action="session_revoke", info=info, actor_id=auth.user.id,
              entity_type="session", details={"revoked": count, "scope": "others"})
    session.commit()
    return count


# ---------- profile and password ----------
def update_profile(session: Session, auth: CurrentAuth, *, full_name: str, phone: str | None) -> User:
    user = auth.user
    user.full_name = full_name
    user.phone = phone
    user.updated_at = utcnow()
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def change_password(session: Session, auth: CurrentAuth, *, current_password: str,
                    new_password: str, info: ClientInfo) -> None:
    user = auth.user
    if not verify_password(current_password, user.password_hash):
        log_event(session, action="password_change_failed", info=info, actor_id=user.id,
                  entity_type="user", entity_id=user.id, success=False,
                  details={"reason": "wrong_current_password"})
        session.commit()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    if verify_password(new_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "New password must be different from the current one")
    user.password_hash = hash_password(new_password)
    user.updated_at = utcnow()
    session.add(user)
    revoke_sessions(session, user.id, except_id=auth.session.id)
    log_event(session, action="password_change", info=info, actor_id=user.id,
              entity_type="user", entity_id=user.id)
    session.commit()
