from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from app.common import ts_field, utcnow


class AuditLog(SQLModel, table=True):
    """Append-only activity log. No endpoint updates or deletes rows."""

    __tablename__ = "audit_logs"

    id: int | None = Field(default=None, primary_key=True)
    actor_id: int | None = Field(default=None, foreign_key="users.id", index=True)
    action: str = Field(max_length=50, index=True)
    entity_type: str | None = Field(default=None, max_length=30)
    entity_id: int | None = Field(default=None)
    success: bool = Field(default=True)
    ip: str = Field(default="unknown", max_length=45, index=True)
    user_agent: str = Field(default="", max_length=300)
    details: dict = Field(default_factory=dict, sa_column=Column(JSON))
    created_at: datetime = ts_field(default_factory=utcnow, index=True)
