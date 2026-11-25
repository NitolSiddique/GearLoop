from datetime import datetime

from sqlmodel import Field, SQLModel

from app.common import ts_field, utcnow


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    full_name: str = Field(max_length=100)
    email: str = Field(max_length=255, unique=True, index=True)  # stored lowercase
    phone: str | None = Field(default=None, max_length=20)
    password_hash: str
    role: str = Field(default="USER", max_length=10, index=True)  # USER | ADMIN
    is_banned: bool = Field(default=False, index=True)
    ban_reason: str | None = Field(default=None, max_length=500)
    banned_at: datetime | None = ts_field(default=None)
    banned_by: int | None = Field(default=None, foreign_key="users.id")
    last_login_at: datetime | None = ts_field(default=None)
    created_at: datetime = ts_field(default_factory=utcnow)
    updated_at: datetime = ts_field(default_factory=utcnow)
