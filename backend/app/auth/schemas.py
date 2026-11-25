import re
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints, field_validator

from app.users.schemas import MeRead

FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]
_PHONE = re.compile(r"^[0-9+\-\s()]{7,20}$")


def validate_password_strength(value: str) -> str:
    """8-128 characters with at least one letter and one digit (FR-AUTH-2)."""
    if not 8 <= len(value) <= 128:
        raise ValueError("Password must be 8 to 128 characters")
    if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValueError("Password must contain at least one letter and one digit")
    return value


def _clean_phone(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    if not _PHONE.match(value):
        raise ValueError("Phone number is not valid")
    return value


class RegisterRequest(BaseModel):
    full_name: FullName
    email: EmailStr
    phone: str | None = None
    password: str

    @field_validator("password")
    @classmethod
    def _password(cls, v: str) -> str:
        return validate_password_strength(v)

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str | None) -> str | None:
        return _clean_phone(v)


class ProfileUpdate(BaseModel):
    full_name: FullName
    phone: str | None = None

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str | None) -> str | None:
        return _clean_phone(v)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def _password(cls, v: str) -> str:
        return validate_password_strength(v)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds
    user: MeRead


class SessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    ip: str
    user_agent: str
    created_at: datetime
    last_used_at: datetime
    is_current: bool
