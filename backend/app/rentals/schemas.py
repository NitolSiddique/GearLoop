from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class RentalCreate(BaseModel):
    start_date: date
    end_date: date
    gear_item_ids: list[int] = Field(min_length=1, max_length=20)

    @field_validator("gear_item_ids")
    @classmethod
    def _unique(cls, v: list[int]) -> list[int]:
        if len(set(v)) != len(v):
            raise ValueError("Each gear item can only be listed once")
        return v


class RentalUpdate(RentalCreate):
    """Editing a pending rental replaces its dates and items."""


class RejectRequest(BaseModel):
    reason: Reason


class IssueRequest(BaseModel):
    notes: str | None = Field(default=None, max_length=1000)
    deposit_received: bool = False


class ReturnRequest(BaseModel):
    return_date: date | None = None  # defaults to today (shop timezone)
    notes: str | None = Field(default=None, max_length=1000)


class AssignmentItem(BaseModel):
    gear_item_id: int
    user_id: int | None = None  # null removes the assignment


class AssignRequest(BaseModel):
    assignments: list[AssignmentItem] = Field(min_length=1, max_length=20)


class RentalItemRead(BaseModel):
    gear_item_id: int
    name: str
    daily_rate: float
    deposit: float
    assigned_to: int | None
    assigned_to_name: str | None


class RentalRead(BaseModel):
    id: int
    owner_id: int
    owner_name: str | None
    group_id: int | None
    group_name: str | None
    start_date: date
    end_date: date
    days: int
    status: str
    is_overdue: bool
    total_cost: float
    total_deposit: float
    deposit_received: bool
    late_fee: float
    rejection_reason: str | None
    issue_notes: str | None
    return_notes: str | None
    items: list[RentalItemRead]
    created_at: datetime
    issued_at: datetime | None
    returned_at: datetime | None
    cancelled_at: datetime | None
