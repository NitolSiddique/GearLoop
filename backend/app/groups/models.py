from datetime import datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel

from app.common import ts_field, utcnow


class Group(SQLModel, table=True):
    """A Rental Group: users who share rentals. The owner is implicit (owner_id)."""

    __tablename__ = "groups"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=60, index=True)
    description: str | None = Field(default=None, max_length=500)
    owner_id: int = Field(foreign_key="users.id", index=True)
    deleted_at: datetime | None = ts_field(default=None)
    created_at: datetime = ts_field(default_factory=utcnow)
    updated_at: datetime = ts_field(default_factory=utcnow)


class GroupMember(SQLModel, table=True):
    __tablename__ = "group_members"
    __table_args__ = (UniqueConstraint("group_id", "user_id", name="uq_group_member"),)

    id: int | None = Field(default=None, primary_key=True)
    group_id: int = Field(foreign_key="groups.id", index=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    can_create: bool = Field(default=False)
    can_update: bool = Field(default=False)
    can_assign: bool = Field(default=False)
    added_at: datetime = ts_field(default_factory=utcnow)
