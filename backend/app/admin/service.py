"""Admin dashboard logic: statistics, user management, moderation, audit, security, exports.

The safety rules live here (FR-RBAC-6):
  * an admin cannot change their own role
  * an admin cannot ban themselves or another admin
"""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlalchemy import String, cast, func
from sqlmodel import Session, col, or_, select

from app.admin.schemas import (
    AccountFailures,
    AdminGroupRead,
    AdminUserDetail,
    AdminUserRead,
    AuditRead,
    BulkResult,
    BulkSkip,
    IpFailures,
    SecurityOverview,
    Stats,
)
from app.audit.models import AuditLog
from app.audit.service import log_event
from app.auth.models import AuthSession
from app.auth.schemas import SessionRead
from app.auth.service import revoke_sessions
from app.common import (
    MAX_EXPORT_ROWS,
    ClientInfo,
    Page,
    PageParams,
    as_utc,
    paginate,
    utcnow,
)
from app.config import settings
from app.groups import service as group_service
from app.groups.models import Group, GroupMember
from app.rentals import service as rental_service
from app.rentals.models import Rental
from app.users.models import User


# =====================================================================
# statistics
# =====================================================================
def _count(session: Session, model, *where) -> int:
    return session.exec(select(func.count()).select_from(model).where(*where)).one()


def get_stats(session: Session) -> Stats:
    now = utcnow()
    week = now - timedelta(days=7)
    live_rental = col(Rental.deleted_at).is_(None)
    live_group = col(Group.deleted_at).is_(None)
    by_status = dict(session.exec(
        select(Rental.status, func.count()).where(live_rental).group_by(Rental.status)).all())
    return Stats(
        total_users=_count(session, User),
        banned_users=_count(session, User, User.is_banned == True),  # noqa: E712
        total_records=_count(session, Rental, live_rental),
        total_groups=_count(session, Group, live_group),
        new_users_7d=_count(session, User, User.created_at >= week),
        new_records_7d=_count(session, Rental, live_rental, Rental.created_at >= week),
        new_groups_7d=_count(session, Group, live_group, Group.created_at >= week),
        records_by_status=by_status,
        active_sessions=_count(session, AuthSession, col(AuthSession.revoked_at).is_(None),
                               AuthSession.expires_at > now),
        failed_logins_24h=_count(session, AuditLog, AuditLog.action == "login_failed",
                                 AuditLog.created_at >= now - timedelta(hours=24)),
    )


# =====================================================================
# users: list, detail
# =====================================================================
@dataclass
class UserFilters:
    q: str | None = None
    role: str | None = None
    status: Literal["active", "banned"] | None = None


USER_SORTS = {"created_at": User.created_at, "full_name": User.full_name, "email": User.email}


def users_stmt(f: UserFilters, sort: str = "created_at", order: str = "desc"):
    """The filtered query behind the user list AND the users CSV export."""
    stmt = select(User)
    if f.q:
        like = f"%{f.q.strip()}%"
        stmt = stmt.where(col(User.full_name).ilike(like) | col(User.email).ilike(like))
    if f.role:
        stmt = stmt.where(User.role == f.role)
    if f.status == "banned":
        stmt = stmt.where(User.is_banned == True)  # noqa: E712
    elif f.status == "active":
        stmt = stmt.where(User.is_banned == False)  # noqa: E712
    column = USER_SORTS[sort]
    return stmt.order_by(column.desc() if order == "desc" else column.asc(), User.id)


def list_users(session: Session, params: PageParams, f: UserFilters, sort: str,
               order: str) -> Page[AdminUserRead]:
    rows, total = paginate(session, users_stmt(f, sort, order), params)
    return Page(items=[AdminUserRead.model_validate(u) for u in rows], total=total,
                page=params.page, size=params.size)


def _get_user(session: Session, user_id: int) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return user


def _audit_read(log: AuditLog, name: str | None, email: str | None) -> AuditRead:
    return AuditRead(id=log.id, actor_id=log.actor_id, actor_name=name, actor_email=email,
                     action=log.action, entity_type=log.entity_type, entity_id=log.entity_id,
                     success=log.success, ip=log.ip, user_agent=log.user_agent,
                     details=log.details or {}, created_at=log.created_at)


def user_detail(session: Session, user_id: int) -> AdminUserDetail:
    """Profile + records + groups + active sessions + recent activity (FR-ADM-4)."""
    user = _get_user(session, user_id)
    live = (Rental.owner_id == user.id, col(Rental.deleted_at).is_(None))
    recent = session.exec(select(Rental).where(*live)
                          .order_by(Rental.created_at.desc()).limit(20)).all()
    now = utcnow()
    sessions = [
        SessionRead(id=str(s.id), ip=s.ip, user_agent=s.user_agent, created_at=s.created_at,
                    last_used_at=s.last_used_at, is_current=False)
        for s in session.exec(
            select(AuthSession).where(AuthSession.user_id == user.id,
                                      col(AuthSession.revoked_at).is_(None))
            .order_by(AuthSession.last_used_at.desc())).all()
        if as_utc(s.expires_at) >= now
    ]
    activity = session.exec(
        select(AuditLog).where(or_(AuditLog.actor_id == user.id,
                                   (AuditLog.entity_type == "user") & (AuditLog.entity_id == user.id)))
        .order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(20)).all()
    return AdminUserDetail(
        **AdminUserRead.model_validate(user).model_dump(),
        rentals=rental_service.serialize_rentals(session, list(recent)),
        rental_count=_count(session, Rental, *live),
        groups=group_service.list_my_groups(session, user),
        sessions=sessions,
        recent_activity=[_audit_read(a, user.full_name, user.email) for a in activity],
    )


# =====================================================================
# users: ban, unban, role, sessions  (with the safety rules)
# =====================================================================
def _ban_blocker(actor: User, target: User) -> str | None:
    """Why this admin may not ban the target, or None if allowed."""
    if target.id == actor.id:
        return "You cannot ban yourself"
    if target.role == "ADMIN":
        return "Admins cannot ban another admin"
    return None


def _apply_ban(session: Session, actor: User, target: User, reason: str, info: ClientInfo) -> None:
    now = utcnow()
    target.is_banned, target.ban_reason = True, reason
    target.banned_at, target.banned_by, target.updated_at = now, actor.id, now
    session.add(target)
    revoke_sessions(session, target.id)  # logged out everywhere immediately
    log_event(session, action="ban", info=info, actor_id=actor.id, entity_type="user",
              entity_id=target.id, details={"reason": reason})


def _apply_unban(session: Session, actor: User, target: User, info: ClientInfo) -> None:
    target.is_banned, target.ban_reason = False, None
    target.banned_at, target.banned_by, target.updated_at = None, None, utcnow()
    session.add(target)
    log_event(session, action="unban", info=info, actor_id=actor.id, entity_type="user",
              entity_id=target.id)


def ban_user(session: Session, actor: User, user_id: int, reason: str,
             info: ClientInfo) -> AdminUserRead:
    target = _get_user(session, user_id)
    blocker = _ban_blocker(actor, target)
    if blocker:
        raise HTTPException(status.HTTP_403_FORBIDDEN, blocker)
    if target.is_banned:
        raise HTTPException(status.HTTP_409_CONFLICT, "User is already banned")
    _apply_ban(session, actor, target, reason, info)
    session.commit()
    session.refresh(target)
    return AdminUserRead.model_validate(target)


def unban_user(session: Session, actor: User, user_id: int, info: ClientInfo) -> AdminUserRead:
    target = _get_user(session, user_id)
    if not target.is_banned:
        raise HTTPException(status.HTTP_409_CONFLICT, "User is not banned")
    _apply_unban(session, actor, target, info)
    session.commit()
    session.refresh(target)
    return AdminUserRead.model_validate(target)


def change_role(session: Session, actor: User, user_id: int, new_role: str,
                info: ClientInfo) -> AdminUserRead:
    if user_id == actor.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You cannot change your own role")
    target = _get_user(session, user_id)
    if target.role == new_role:
        raise HTTPException(status.HTTP_409_CONFLICT, f"User already has the role {new_role}")
    old = target.role
    target.role, target.updated_at = new_role, utcnow()
    session.add(target)
    log_event(session, action="role_change", info=info, actor_id=actor.id, entity_type="user",
              entity_id=target.id, details={"from": old, "to": new_role})
    session.commit()
    session.refresh(target)
    return AdminUserRead.model_validate(target)


def revoke_user_sessions(session: Session, actor: User, user_id: int, info: ClientInfo) -> int:
    target = _get_user(session, user_id)
    count = revoke_sessions(session, target.id)
    log_event(session, action="session_revoke", info=info, actor_id=actor.id, entity_type="user",
              entity_id=target.id, details={"revoked": count, "by_admin": True})
    session.commit()
    return count


def bulk_ban(session: Session, actor: User, ids: list[int], reason: str,
             info: ClientInfo) -> BulkResult:
    applied, skipped = [], []
    users = {u.id: u for u in session.exec(select(User).where(col(User.id).in_(ids))).all()}
    for uid in dict.fromkeys(ids):  # keep order, drop duplicates
        target = users.get(uid)
        if target is None:
            skipped.append(BulkSkip(id=uid, reason="User not found"))
        elif (blocker := _ban_blocker(actor, target)):
            skipped.append(BulkSkip(id=uid, reason=blocker))
        elif target.is_banned:
            skipped.append(BulkSkip(id=uid, reason="Already banned"))
        else:
            _apply_ban(session, actor, target, reason, info)
            applied.append(uid)
    session.commit()  # one transaction for the whole batch
    return BulkResult(applied=applied, skipped=skipped)


def bulk_unban(session: Session, actor: User, ids: list[int], info: ClientInfo) -> BulkResult:
    applied, skipped = [], []
    users = {u.id: u for u in session.exec(select(User).where(col(User.id).in_(ids))).all()}
    for uid in dict.fromkeys(ids):
        target = users.get(uid)
        if target is None:
            skipped.append(BulkSkip(id=uid, reason="User not found"))
        elif not target.is_banned:
            skipped.append(BulkSkip(id=uid, reason="Not banned"))
        else:
            _apply_unban(session, actor, target, info)
            applied.append(uid)
    session.commit()
    return BulkResult(applied=applied, skipped=skipped)


# =====================================================================
# content moderation: rentals and groups (delete one or many)
# =====================================================================
def delete_rentals(session: Session, actor: User, ids: list[int], info: ClientInfo) -> BulkResult:
    applied, skipped = [], []
    rentals = {r.id: r for r in session.exec(select(Rental).where(col(Rental.id).in_(ids))).all()}
    for rid in dict.fromkeys(ids):
        rental = rentals.get(rid)
        if rental is None or rental.deleted_at is not None:
            skipped.append(BulkSkip(id=rid, reason="Rental not found"))
        else:
            rental_service.soft_delete(session, rental, actor.id, info)
            applied.append(rid)
    session.commit()
    return BulkResult(applied=applied, skipped=skipped)


def delete_groups(session: Session, actor: User, ids: list[int], info: ClientInfo) -> BulkResult:
    applied, skipped = [], []
    groups = {g.id: g for g in session.exec(select(Group).where(col(Group.id).in_(ids))).all()}
    for gid in dict.fromkeys(ids):
        group = groups.get(gid)
        if group is None or group.deleted_at is not None:
            skipped.append(BulkSkip(id=gid, reason="Group not found"))
        else:
            group_service.delete_group(session, group, actor.id, info, as_admin=True)
            applied.append(gid)
    session.commit()
    return BulkResult(applied=applied, skipped=skipped)


def groups_stmt(q: str | None = None, owner_id: int | None = None):
    stmt = (select(Group, User.full_name, User.email)
            .join(User, User.id == Group.owner_id)
            .where(col(Group.deleted_at).is_(None)))
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(col(Group.name).ilike(like) | col(User.full_name).ilike(like)
                          | col(User.email).ilike(like))
    if owner_id:
        stmt = stmt.where(Group.owner_id == owner_id)
    return stmt.order_by(Group.created_at.desc(), Group.id.desc())


def _group_reads(session: Session, rows) -> list[AdminGroupRead]:
    ids = [g.id for g, _, _ in rows]
    if not ids:
        return []
    members = dict(session.exec(select(GroupMember.group_id, func.count())
                                .where(col(GroupMember.group_id).in_(ids))
                                .group_by(GroupMember.group_id)).all())
    rentals = dict(session.exec(select(Rental.group_id, func.count())
                                .where(col(Rental.group_id).in_(ids), col(Rental.deleted_at).is_(None))
                                .group_by(Rental.group_id)).all())
    return [AdminGroupRead(id=g.id, name=g.name, description=g.description, owner_id=g.owner_id,
                           owner_name=name, owner_email=email, member_count=members.get(g.id, 0),
                           rental_count=rentals.get(g.id, 0), created_at=g.created_at)
            for g, name, email in rows]


def list_groups(session: Session, params: PageParams, q: str | None,
                owner_id: int | None) -> Page[AdminGroupRead]:
    rows, total = paginate(session, groups_stmt(q, owner_id), params)
    return Page(items=_group_reads(session, rows), total=total, page=params.page, size=params.size)


# =====================================================================
# audit log
# =====================================================================
@dataclass
class AuditFilters:
    action: str | None = None
    user_id: int | None = None
    ip: str | None = None
    success: bool | None = None
    date_from: date | None = None
    date_to: date | None = None
    q: str | None = None


def _day_start(day: date) -> datetime:
    """Midnight at the start of `day` in the shop timezone, expressed in UTC.

    Converting to UTC matters: audit times are stored in UTC, and SQLite ignores the offset of a
    timezone-aware value, so comparing with a Dhaka-local datetime would be off by 6 hours.
    """
    local = datetime.combine(day, time.min, tzinfo=ZoneInfo(settings.shop_timezone))
    return local.astimezone(timezone.utc)


def audit_stmt(f: AuditFilters):
    """The filtered query behind the audit list AND the activity CSV export."""
    stmt = (select(AuditLog, User.full_name, User.email)
            .join(User, User.id == AuditLog.actor_id, isouter=True))
    if f.action:
        stmt = stmt.where(col(AuditLog.action).in_([a.strip() for a in f.action.split(",") if a.strip()]))
    if f.user_id:
        stmt = stmt.where(AuditLog.actor_id == f.user_id)
    if f.ip:
        stmt = stmt.where(col(AuditLog.ip).ilike(f"{f.ip.strip()}%"))
    if f.success is not None:
        stmt = stmt.where(AuditLog.success == f.success)
    if f.date_from:
        stmt = stmt.where(AuditLog.created_at >= _day_start(f.date_from))
    if f.date_to:
        stmt = stmt.where(AuditLog.created_at < _day_start(f.date_to + timedelta(days=1)))
    if f.q:
        like = f"%{f.q.strip()}%"
        stmt = stmt.where(or_(
            col(AuditLog.action).ilike(like), col(AuditLog.ip).ilike(like),
            col(AuditLog.user_agent).ilike(like), col(AuditLog.entity_type).ilike(like),
            col(User.full_name).ilike(like), col(User.email).ilike(like),
            cast(AuditLog.details, String).ilike(like),  # also finds the email typed in a failed login
        ))
    return stmt.order_by(AuditLog.created_at.desc(), AuditLog.id.desc())


def list_audit(session: Session, params: PageParams, f: AuditFilters) -> Page[AuditRead]:
    rows, total = paginate(session, audit_stmt(f), params)
    return Page(items=[_audit_read(log, name, email) for log, name, email in rows], total=total,
                page=params.page, size=params.size)


# =====================================================================
# security view: failed logins by IP and by account
# =====================================================================
def security_overview(session: Session, hours: int) -> SecurityOverview:
    since = utcnow() - timedelta(hours=hours)
    failures = session.exec(
        select(AuditLog).where(AuditLog.action == "login_failed", AuditLog.created_at >= since)
        .order_by(AuditLog.created_at.desc()).limit(20_000)).all()
    by_ip: dict[str, dict] = {}
    by_account: dict[str, dict] = {}
    for f in failures:
        email = (f.details or {}).get("email") or "(unknown)"
        ip_row = by_ip.setdefault(f.ip, {"failures": 0, "accounts": set(), "last": f.created_at})
        ip_row["failures"] += 1
        ip_row["accounts"].add(email)
        acc_row = by_account.setdefault(email, {"failures": 0, "ips": set(), "last": f.created_at})
        acc_row["failures"] += 1
        acc_row["ips"].add(f.ip)
    top_ip = sorted(by_ip.items(), key=lambda kv: kv[1]["failures"], reverse=True)[:50]
    top_acc = sorted(by_account.items(), key=lambda kv: kv[1]["failures"], reverse=True)[:50]
    return SecurityOverview(
        hours=hours, total_failures=len(failures), distinct_ips=len(by_ip),
        distinct_accounts=len(by_account),
        by_ip=[IpFailures(ip=ip, failures=v["failures"], accounts=len(v["accounts"]),
                          last_attempt=v["last"]) for ip, v in top_ip],
        by_account=[AccountFailures(email=e, failures=v["failures"], ips=len(v["ips"]),
                                    last_attempt=v["last"]) for e, v in top_acc],
    )


# =====================================================================
# CSV exports (same filters as the lists; every export is logged)
# =====================================================================
def _log_export(session: Session, actor: User, info: ClientInfo, dataset: str,
                filters: dict, rows: int) -> None:
    log_event(session, action="export", info=info, actor_id=actor.id, entity_type=dataset,
              details={"dataset": dataset, "rows": rows,
                       "filters": {k: str(v) for k, v in filters.items() if v not in (None, "")}})
    session.commit()


def export_users(session: Session, actor: User, f: UserFilters, sort: str, order: str,
                 info: ClientInfo):
    users = session.exec(users_stmt(f, sort, order).limit(MAX_EXPORT_ROWS)).all()
    header = ["id", "full_name", "email", "phone", "role", "is_banned", "ban_reason",
              "last_login_at", "created_at"]
    # Build plain rows BEFORE committing the audit entry: commit expires ORM objects.
    rows = [[u.id, u.full_name, u.email, u.phone, u.role, u.is_banned, u.ban_reason,
             u.last_login_at, u.created_at] for u in users]
    _log_export(session, actor, info, "users", {"q": f.q, "role": f.role, "status": f.status}, len(rows))
    return "users.csv", header, rows


def export_rentals(session: Session, actor: User, info: ClientInfo, **filters):
    rentals = session.exec(rental_service.all_rentals_stmt(**filters).limit(MAX_EXPORT_ROWS)).all()
    header = ["id", "owner_id", "owner_name", "group", "status", "start_date", "end_date", "days",
              "items", "total_cost", "total_deposit", "deposit_received", "late_fee", "created_at"]
    rows = []
    for i in range(0, len(rentals), 500):  # serialize in chunks of 500
        for r in rental_service.serialize_rentals(session, list(rentals[i:i + 500])):
            rows.append([r.id, r.owner_id, r.owner_name, r.group_name, r.status, r.start_date,
                         r.end_date, r.days, "; ".join(item.name for item in r.items), r.total_cost,
                         r.total_deposit, r.deposit_received, r.late_fee, r.created_at])
    logged = {("status" if k == "status_filter" else k): v for k, v in filters.items()}
    _log_export(session, actor, info, "rentals", logged, len(rows))
    return "rentals.csv", header, rows


def export_activity(session: Session, actor: User, f: AuditFilters, info: ClientInfo):
    found = session.exec(audit_stmt(f).limit(MAX_EXPORT_ROWS)).all()
    header = ["time", "user", "email", "action", "entity", "entity_id", "success", "ip", "browser",
              "details"]
    rows = [[log.created_at, name, email, log.action, log.entity_type, log.entity_id, log.success,
             log.ip, log.user_agent, str(log.details or {})] for log, name, email in found]
    _log_export(session, actor, info, "activity",
                {"action": f.action, "user_id": f.user_id, "ip": f.ip, "success": f.success,
                 "from": f.date_from, "to": f.date_to, "q": f.q}, len(rows))
    return "activity.csv", header, rows
