"""Request dependencies: DB session and the authenticated caller."""
import uuid
from dataclasses import dataclass
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.auth.models import AuthSession
from app.common import as_utc, utcnow
from app.database import get_session
from app.security import decode_access_token
from app.users.models import User

SessionDep = Annotated[Session, Depends(get_session)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def unauthorized(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


@dataclass
class CurrentAuth:
    user: User
    session: AuthSession


def get_current_auth(
    session: SessionDep, token: Annotated[str | None, Depends(oauth2_scheme)]
) -> CurrentAuth:
    """Runs on every protected request (FR-AUTH-10, FR-AUTH-11).

    1. Verify signature, expiry and type of the JWT      -> 401
    2. Load the user from the database                    -> 401 if missing
    3. Banned users are rejected immediately              -> 403
    4. The login session must exist and still be valid    -> 401
    """
    if not token:
        raise unauthorized()
    try:
        claims = decode_access_token(token)
        user_id = int(claims["sub"])
        session_id = uuid.UUID(claims["sid"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise unauthorized("Invalid or expired token")

    user = session.get(User, user_id)
    if user is None:
        raise unauthorized("Invalid or expired token")
    if user.is_banned:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is banned")

    auth_session = session.get(AuthSession, session_id)
    if (
        auth_session is None
        or auth_session.user_id != user.id
        or auth_session.revoked_at is not None
        or as_utc(auth_session.expires_at) < utcnow()
    ):
        raise unauthorized("Session expired or revoked")
    return CurrentAuth(user=user, session=auth_session)


AuthDep = Annotated[CurrentAuth, Depends(get_current_auth)]

# Convenience alias: IP address and browser of the caller (for the audit log).
from app.common import ClientInfo, client_info  # noqa: E402

InfoDep = Annotated[ClientInfo, Depends(client_info)]
