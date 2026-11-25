"""Group permissions: who may do what inside a group (FR-GRP-3, FR-GRP-4)."""
from dataclasses import dataclass

from fastapi import HTTPException, status
from sqlmodel import Session, col, select

from app.groups.models import Group, GroupMember
from app.rbac.permissions import Perm, permissions_for
from app.users.models import User


@dataclass
class GroupAccess:
    group: Group
    is_owner: bool = False
    can_create: bool = False
    can_update: bool = False
    can_assign: bool = False
    admin_view: bool = False  # an admin looking at a group they are not part of (read only)

    @property
    def role(self) -> str:
        if self.is_owner:
            return "owner"
        return "admin" if self.admin_view else "member"


def find_access(session: Session, group_id: int, user: User) -> GroupAccess | None:
    """Return the user's access to a group, or None if they are not the owner or a member."""
    group = session.get(Group, group_id)
    if group is None or group.deleted_at is not None:
        return None
    if group.owner_id == user.id:  # the owner implicitly holds every permission
        return GroupAccess(group, True, True, True, True)
    member = session.exec(
        select(GroupMember).where(
            GroupMember.group_id == group_id, GroupMember.user_id == user.id
        )
    ).first()
    if member:
        return GroupAccess(group, False, member.can_create, member.can_update, member.can_assign)
    return None


def get_group_access(
    session: Session, group_id: int, user: User, *, admin_read: bool = False
) -> GroupAccess:
    """404 if the group does not exist or the user may not see it (they are not in it)."""
    access = find_access(session, group_id, user)
    if access:
        return access
    if admin_read and Perm.GROUP_READ_ALL in permissions_for(user.role):
        group = session.get(Group, group_id)
        if group is not None and group.deleted_at is None:
            return GroupAccess(group, admin_view=True)
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Group not found")


def require_owner(access: GroupAccess) -> None:
    if not access.is_owner:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the group owner can do this")


def require_flag(access: GroupAccess, flag: str) -> None:
    """flag is 'create', 'update' or 'assign'."""
    if not getattr(access, f"can_{flag}"):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, f"Requires the '{flag}' permission in this group"
        )


def group_member_ids(session: Session, group_id: int) -> set[int]:
    """Owner and member ids of a group."""
    group = session.get(Group, group_id)
    ids = set(session.exec(select(GroupMember.user_id).where(GroupMember.group_id == group_id)).all())
    if group:
        ids.add(group.owner_id)
    return ids
