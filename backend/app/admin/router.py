"""Admin dashboard endpoints. Thin on purpose: access policy here, all logic in service.py."""
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status

from app.admin import service
from app.admin.schemas import (
    AdminGroupRead,
    AdminUserDetail,
    AdminUserRead,
    AuditRead,
    BanRequest,
    BulkBanRequest,
    BulkIds,
    BulkResult,
    RoleChange,
    SecurityOverview,
    Stats,
)
from app.common import Page, PageParams, csv_response, page_params
from app.deps import CurrentAuth, InfoDep, SessionDep
from app.rbac import Perm, require_permission
from app.rentals import service as rental_service
from app.rentals.schemas import RentalRead

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def _perm(*permissions: str):
    return Annotated[CurrentAuth, Depends(require_permission(*permissions))]


StatsReader = _perm(Perm.STATS_READ)
UserReader = _perm(Perm.USER_READ)
UserBanner = _perm(Perm.USER_BAN)
RoleChanger = _perm(Perm.USER_ROLE)
SessionRevoker = _perm(Perm.SESSION_REVOKE_ANY)
RentalReader = _perm(Perm.RENTAL_READ_ALL)
RentalDeleter = _perm(Perm.RENTAL_DELETE_ANY)
GroupReader = _perm(Perm.GROUP_READ_ALL)
GroupDeleter = _perm(Perm.GROUP_DELETE_ANY)
AuditReader = _perm(Perm.AUDIT_READ)
SecurityReader = _perm(Perm.SECURITY_READ)
UserExporter = _perm(Perm.EXPORT_READ, Perm.USER_READ)
RentalExporter = _perm(Perm.EXPORT_READ, Perm.RENTAL_READ_ALL)
ActivityExporter = _perm(Perm.EXPORT_READ, Perm.AUDIT_READ)

Pager = Annotated[PageParams, Depends(page_params)]
RentalStatus = Literal["PENDING", "APPROVED", "REJECTED", "ISSUED", "RETURNED", "CANCELLED"]


# ---------- filters shared by a list endpoint and its CSV export ----------
def user_filters(
    q: str | None = Query(None, max_length=100),
    role: Literal["USER", "ADMIN"] | None = None,
    status_filter: Literal["active", "banned"] | None = Query(None, alias="status"),
) -> service.UserFilters:
    return service.UserFilters(q=q, role=role, status=status_filter)


def audit_filters(
    action: str | None = Query(None, max_length=200, description="One or more actions, comma separated"),
    user_id: int | None = None,
    ip: str | None = Query(None, max_length=45),
    success: bool | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    q: str | None = Query(None, max_length=100),
) -> service.AuditFilters:
    return service.AuditFilters(action=action, user_id=user_id, ip=ip, success=success,
                                date_from=date_from, date_to=date_to, q=q)


UserFilterDep = Annotated[service.UserFilters, Depends(user_filters)]
AuditFilterDep = Annotated[service.AuditFilters, Depends(audit_filters)]
UserSort = Literal["created_at", "full_name", "email"]
SortOrder = Literal["asc", "desc"]


# ---------- overview ----------
@router.get("/stats", response_model=Stats)
def stats(session: SessionDep, auth: StatsReader):
    return service.get_stats(session)


# ---------- users ----------
@router.get("/users", response_model=Page[AdminUserRead])
def list_users(session: SessionDep, auth: UserReader, params: Pager, filters: UserFilterDep,
               sort: UserSort = "created_at", order: SortOrder = "desc"):
    return service.list_users(session, params, filters, sort, order)


@router.post("/users/bulk-ban", response_model=BulkResult)
def bulk_ban(data: BulkBanRequest, session: SessionDep, auth: UserBanner, info: InfoDep):
    return service.bulk_ban(session, auth.user, data.ids, data.reason, info)


@router.post("/users/bulk-unban", response_model=BulkResult)
def bulk_unban(data: BulkIds, session: SessionDep, auth: UserBanner, info: InfoDep):
    return service.bulk_unban(session, auth.user, data.ids, info)


@router.get("/users/{user_id}", response_model=AdminUserDetail)
def user_detail(user_id: int, session: SessionDep, auth: UserReader):
    return service.user_detail(session, user_id)


@router.post("/users/{user_id}/ban", response_model=AdminUserRead)
def ban_user(user_id: int, data: BanRequest, session: SessionDep, auth: UserBanner, info: InfoDep):
    return service.ban_user(session, auth.user, user_id, data.reason, info)


@router.post("/users/{user_id}/unban", response_model=AdminUserRead)
def unban_user(user_id: int, session: SessionDep, auth: UserBanner, info: InfoDep):
    return service.unban_user(session, auth.user, user_id, info)


@router.patch("/users/{user_id}/role", response_model=AdminUserRead)
def change_role(user_id: int, data: RoleChange, session: SessionDep, auth: RoleChanger,
                info: InfoDep):
    return service.change_role(session, auth.user, user_id, data.role, info)


@router.delete("/users/{user_id}/sessions")
def revoke_sessions(user_id: int, session: SessionDep, auth: SessionRevoker, info: InfoDep):
    return {"revoked": service.revoke_user_sessions(session, auth.user, user_id, info)}


# ---------- moderation: rentals ("records") ----------
@router.get("/rentals", response_model=Page[RentalRead])
def list_rentals(
    session: SessionDep, auth: RentalReader, params: Pager,
    status_filter: RentalStatus | None = Query(None, alias="status"),
    start_from: date | None = None, end_to: date | None = None,
    owner_id: int | None = None, group_id: int | None = None,
    q: str | None = Query(None, max_length=100),
):
    return rental_service.list_all_rentals(
        session, params, status_filter=status_filter, start_from=start_from, end_to=end_to,
        owner_id=owner_id, group_id=group_id, q=q)


@router.post("/rentals/bulk-delete", response_model=BulkResult)
def bulk_delete_rentals(data: BulkIds, session: SessionDep, auth: RentalDeleter, info: InfoDep):
    return service.delete_rentals(session, auth.user, data.ids, info)


@router.delete("/rentals/{rental_id}", response_model=BulkResult)
def delete_rental(rental_id: int, session: SessionDep, auth: RentalDeleter, info: InfoDep):
    return service.delete_rentals(session, auth.user, [rental_id], info)


# ---------- moderation: groups ----------
@router.get("/groups", response_model=Page[AdminGroupRead])
def list_groups(session: SessionDep, auth: GroupReader, params: Pager,
                q: str | None = Query(None, max_length=100), owner_id: int | None = None):
    return service.list_groups(session, params, q, owner_id)


@router.post("/groups/bulk-delete", response_model=BulkResult)
def bulk_delete_groups(data: BulkIds, session: SessionDep, auth: GroupDeleter, info: InfoDep):
    return service.delete_groups(session, auth.user, data.ids, info)


@router.delete("/groups/{group_id}", response_model=BulkResult)
def delete_group(group_id: int, session: SessionDep, auth: GroupDeleter, info: InfoDep):
    return service.delete_groups(session, auth.user, [group_id], info)


# ---------- activity log and security view ----------
@router.get("/audit", response_model=Page[AuditRead])
def audit_log(session: SessionDep, auth: AuditReader, params: Pager, filters: AuditFilterDep):
    return service.list_audit(session, params, filters)


@router.get("/security", response_model=SecurityOverview)
def security(session: SessionDep, auth: SecurityReader,
             hours: int = Query(24, ge=1, le=720)):
    return service.security_overview(session, hours)


# ---------- CSV exports (same filters as the lists) ----------
@router.get("/export/users.csv")
def export_users(session: SessionDep, auth: UserExporter, info: InfoDep, filters: UserFilterDep,
                 sort: UserSort = "created_at", order: SortOrder = "desc"):
    return csv_response(*service.export_users(session, auth.user, filters, sort, order, info))


@router.get("/export/rentals.csv")
def export_rentals(
    session: SessionDep, auth: RentalExporter, info: InfoDep,
    status_filter: RentalStatus | None = Query(None, alias="status"),
    start_from: date | None = None, end_to: date | None = None,
    owner_id: int | None = None, group_id: int | None = None,
    q: str | None = Query(None, max_length=100),
):
    return csv_response(*service.export_rentals(
        session, auth.user, info, status_filter=status_filter, start_from=start_from,
        end_to=end_to, owner_id=owner_id, group_id=group_id, q=q))


@router.get("/export/activity.csv")
def export_activity(session: SessionDep, auth: ActivityExporter, info: InfoDep,
                    filters: AuditFilterDep):
    return csv_response(*service.export_activity(session, auth.user, filters, info))
