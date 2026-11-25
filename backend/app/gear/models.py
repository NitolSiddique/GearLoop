from datetime import datetime
from decimal import Decimal

from sqlmodel import Field, SQLModel

from app.common import ts_field, utcnow


class GearItem(SQLModel, table=True):
    __tablename__ = "gear_items"

    id: int | None = Field(default=None, primary_key=True)
    category_id: int = Field(foreign_key="categories.id", index=True)
    name: str = Field(max_length=120, index=True)
    description: str | None = Field(default=None, max_length=2000)
    size_model: str | None = Field(default=None, max_length=100)
    daily_rate: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    deposit_amount: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    condition: str = Field(default="GOOD", max_length=10)  # NEW | GOOD | FAIR | POOR
    status: str = Field(default="AVAILABLE", max_length=12, index=True)  # AVAILABLE | MAINTENANCE | RETIRED
    is_active: bool = Field(default=True, index=True)
    created_at: datetime = ts_field(default_factory=utcnow)
    updated_at: datetime = ts_field(default_factory=utcnow)
