from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str | None
    role: str
    created_at: datetime


class MeRead(UserRead):
    """The user plus what the UI may show. Permissions are a hint only: the server decides."""

    permissions: list[str]
