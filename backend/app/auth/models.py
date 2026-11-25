import uuid
from datetime import datetime

from sqlmodel import Field, SQLModel

from app.common import ts_field, utcnow


class AuthSession(SQLModel, table=True):
    """One login on one device. Holds the hash of the current refresh token."""

    __tablename__ = "auth_sessions"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)  # also the JWT "sid"
    user_id: int = Field(foreign_key="users.id", index=True)
    token_hash: str = Field(max_length=64, unique=True, index=True)  # SHA-256 of refresh token
    prev_token_hash: str | None = Field(default=None, max_length=64, index=True)
    rotated_at: datetime | None = ts_field(default=None)
    ip: str = Field(default="unknown", max_length=45)
    user_agent: str = Field(default="", max_length=300)
    created_at: datetime = ts_field(default_factory=utcnow)
    last_used_at: datetime = ts_field(default_factory=utcnow)
    expires_at: datetime = ts_field()
    revoked_at: datetime | None = ts_field(default=None)
