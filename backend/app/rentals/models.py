from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel

from app.common import ts_field, utcnow


class Rental(SQLModel, table=True):
    """A booking. owner_id is the user who created it (the record owner)."""

    __tablename__ = "rentals"

    id: int | None = Field(default=None, primary_key=True)
    owner_id: int = Field(foreign_key="users.id", index=True)
    group_id: int | None = Field(default=None, foreign_key="groups.id", index=True)
    start_date: date = Field(index=True)
    end_date: date = Field(index=True)
    # PENDING | APPROVED | REJECTED | ISSUED | RETURNED | CANCELLED
    status: str = Field(default="PENDING", max_length=10, index=True)
    total_cost: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    total_deposit: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    deposit_received: bool = Field(default=False)
    late_fee: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    rejection_reason: str | None = Field(default=None, max_length=500)
    issue_notes: str | None = Field(default=None, max_length=1000)
    return_notes: str | None = Field(default=None, max_length=1000)
    approved_by: int | None = Field(default=None, foreign_key="users.id")
    issued_by: int | None = Field(default=None, foreign_key="users.id")
    returned_by: int | None = Field(default=None, foreign_key="users.id")
    issued_at: datetime | None = ts_field(default=None)
    returned_at: datetime | None = ts_field(default=None)
    cancelled_at: datetime | None = ts_field(default=None)
    deleted_at: datetime | None = ts_field(default=None, index=True)  # soft delete
    deleted_by: int | None = Field(default=None, foreign_key="users.id")
    created_at: datetime = ts_field(default_factory=utcnow)
    updated_at: datetime = ts_field(default_factory=utcnow)


class RentalItem(SQLModel, table=True):
    __tablename__ = "rental_items"
    __table_args__ = (UniqueConstraint("rental_id", "gear_item_id", name="uq_rental_item"),)

    id: int | None = Field(default=None, primary_key=True)
    rental_id: int = Field(foreign_key="rentals.id", index=True)
    gear_item_id: int = Field(foreign_key="gear_items.id", index=True)
    daily_rate_snapshot: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    deposit_snapshot: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    assigned_to: int | None = Field(default=None, foreign_key="users.id")
