from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.auth.schemas import SessionRead
from app.groups.schemas import GroupSummary
from app.rentals.schemas import RentalRead

Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


# ---------- statistics ----------
class Stats(BaseModel):
    total_users: int
    banned_users: int
    total_records: int  # rentals that are not deleted
    total_groups: int
    new_users_7d: int
    new_records_7d: int
    new_groups_7d: int
    records_by_status: dict[str, int]
    active_sessions: int
    failed_logins_24h: int


# ---------- users ----------
class AdminUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str | None
    role: str
    is_banned: bool
    ban_reason: str | None
    banned_at: datetime | None
    last_login_at: datetime | None
    created_at: datetime


class AuditRead(BaseModel):
    id: int
    actor_id: int | None
    actor_name: str | None
    actor_email: str | None
    action: str
    entity_type: str | None
    entity_id: int | None
    success: bool
    ip: str
    user_agent: str
    details: dict
    created_at: datetime


class AdminUserDetail(AdminUserRead):
    rentals: list[RentalRead]  # the user's most recent records
    rental_count: int
    groups: list[GroupSummary]
    sessions: list[SessionRead]
    recent_activity: list[AuditRead]


class BanRequest(BaseModel):
    reason: Reason


class RoleChange(BaseModel):
    role: Literal["USER", "ADMIN"]


class BulkBanRequest(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=100)
    reason: Reason


class BulkIds(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=100)


class BulkSkip(BaseModel):
    id: int
    reason: str


class BulkResult(BaseModel):
    applied: list[int]
    skipped: list[BulkSkip]


# ---------- moderation ----------
class AdminGroupRead(BaseModel):
    id: int
    name: str
    description: str | None
    owner_id: int
    owner_name: str | None
    owner_email: str | None
    member_count: int
    rental_count: int
    created_at: datetime


# ---------- security view ----------
class IpFailures(BaseModel):
    ip: str
    failures: int
    accounts: int
    last_attempt: datetime


class AccountFailures(BaseModel):
    email: str
    failures: int
    ips: int
    last_attempt: datetime


class SecurityOverview(BaseModel):
    hours: int
    total_failures: int
    distinct_ips: int
    distinct_accounts: int
    by_ip: list[IpFailures]
    by_account: list[AccountFailures]
