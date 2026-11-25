from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Condition = Literal["NEW", "GOOD", "FAIR", "POOR"]
GearStatus = Literal["AVAILABLE", "MAINTENANCE", "RETIRED"]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Money = Annotated[Decimal, Field(ge=0, le=1_000_000, max_digits=10, decimal_places=2)]


class GearCreate(BaseModel):
    category_id: int
    name: Name
    description: str | None = Field(default=None, max_length=2000)
    size_model: str | None = Field(default=None, max_length=100)
    daily_rate: Annotated[Decimal, Field(gt=0, le=1_000_000, max_digits=10, decimal_places=2)]
    deposit_amount: Money = Decimal("0")
    condition: Condition = "GOOD"
    status: GearStatus = "AVAILABLE"


class GearUpdate(GearCreate):
    pass


class GearStatusUpdate(BaseModel):
    status: GearStatus


class GearRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    category_name: str | None = None
    name: str
    description: str | None
    size_model: str | None
    daily_rate: float
    deposit_amount: float
    condition: str
    status: str
    is_active: bool
    created_at: datetime


class BookedRange(BaseModel):
    start_date: date
    end_date: date
    status: str
