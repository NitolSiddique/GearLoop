from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, StringConstraints

GroupName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=60)]


class GroupCreate(BaseModel):
    name: GroupName
    description: str | None = Field(default=None, max_length=500)


class GroupUpdate(GroupCreate):
    pass


class MemberAdd(BaseModel):
    email: EmailStr
    can_create: bool = False
    can_update: bool = False
    can_assign: bool = False


class MemberUpdate(BaseModel):
    can_create: bool
    can_update: bool
    can_assign: bool


class MyPermissions(BaseModel):
    create: bool
    update: bool
    assign: bool


class GroupSummary(BaseModel):
    id: int
    name: str
    description: str | None
    owner_id: int
    owner_name: str | None
    member_count: int  # members excluding the owner
    my_role: str  # owner | member | admin (read-only admin view)
    my_permissions: MyPermissions
    created_at: datetime


class MemberRead(BaseModel):
    user_id: int
    full_name: str
    email: str
    can_create: bool
    can_update: bool
    can_assign: bool


class GroupDetail(GroupSummary):
    members: list[MemberRead]
