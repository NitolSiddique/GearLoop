"""Ownership rules for rentals: who may see and change a record (FR-RBAC-5).

Owners and group members see a rental; everybody else gets 404. Admins see all
rentals through the rental:read:all permission.
"""
from fastapi import HTTPException, status
from sqlmodel import Session

from app.deps import CurrentAuth
from app.rbac.groups import find_access
from app.rbac.permissions import Perm, permissions_for
from app.rentals.models import Rental
from app.users.models import User


def get_visible_rental(session: Session, rental_id: int, auth: CurrentAuth) -> Rental:
    """Owner, group members, and admins (rental:read:all) can see it. Everyone else gets 404."""
    rental = session.get(Rental, rental_id)
    if rental is None or rental.deleted_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Rental not found")
    user = auth.user
    if rental.owner_id == user.id or Perm.RENTAL_READ_ALL in permissions_for(user.role):
        return rental
    if rental.group_id and find_access(session, rental.group_id, user):
        return rental
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Rental not found")


def can_change(session: Session, rental: Rental, user: User, flag: str = "update") -> bool:
    """The rental's owner, or (for a group rental) a member holding the given group flag."""
    if rental.owner_id == user.id:
        return True
    if rental.group_id:
        access = find_access(session, rental.group_id, user)
        return bool(access and getattr(access, f"can_{flag}"))
    return False


def require_change(session: Session, rental: Rental, user: User, flag: str = "update") -> None:
    if not can_change(session, rental, user, flag):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You are not allowed to change this rental")
