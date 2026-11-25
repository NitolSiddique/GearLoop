"""Group rules: only the owner manages the group; members act through their flags."""
from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, or_, select

from app.audit.service import log_event
from app.common import ClientInfo, utcnow
from app.rbac import GroupAccess
from app.groups.models import Group, GroupMember
from app.groups.schemas import GroupDetail, GroupSummary, MemberRead, MyPermissions
from app.rentals.models import Rental, RentalItem
from app.users.models import User


def _conflict(message: str) -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, message)


def _name_taken(session: Session, owner_id: int, name: str, exclude_id: int | None = None) -> bool:
    stmt = select(Group.id).where(
        Group.owner_id == owner_id,
        col(Group.deleted_at).is_(None),
        func.lower(Group.name) == name.lower(),
    )
    if exclude_id is not None:
        stmt = stmt.where(Group.id != exclude_id)
    return session.exec(stmt).first() is not None


# ---------- group ----------
def create_group(session: Session, owner: User, name: str, description: str | None,
                 info: ClientInfo) -> Group:
    if _name_taken(session, owner.id, name):
        raise _conflict("You already have a group with this name")
    group = Group(name=name, description=description, owner_id=owner.id)
    session.add(group)
    session.flush()
    log_event(session, action="group_create", info=info, actor_id=owner.id,
              entity_type="group", entity_id=group.id, details={"name": name})
    session.commit()
    session.refresh(group)
    return group


def rename_group(session: Session, group: Group, actor: User, name: str,
                 description: str | None, info: ClientInfo) -> Group:
    if _name_taken(session, group.owner_id, name, exclude_id=group.id):
        raise _conflict("You already have a group with this name")
    old = group.name
    group.name, group.description, group.updated_at = name, description, utcnow()
    session.add(group)
    log_event(session, action="group_rename", info=info, actor_id=actor.id,
              entity_type="group", entity_id=group.id, details={"from": old, "to": name})
    session.commit()
    session.refresh(group)
    return group


def delete_group(session: Session, group: Group, actor_id: int, info: ClientInfo,
                 *, as_admin: bool = False) -> None:
    """Soft delete a group.

    Owner: refused while the group has approved/issued rentals; pending ones are cancelled.
    Admin moderation (as_admin): always allowed; pending and approved rentals are cancelled so
    the gear is released. Issued rentals are left alone (the gear is physically out).
    """
    rentals = session.exec(
        select(Rental).where(Rental.group_id == group.id, col(Rental.deleted_at).is_(None))
    ).all()
    if not as_admin and any(r.status in ("APPROVED", "ISSUED") for r in rentals):
        raise _conflict("This group has approved or issued rentals. Finish or cancel them first")
    cancellable = ("PENDING", "APPROVED") if as_admin else ("PENDING",)
    now = utcnow()
    for r in rentals:
        if r.status in cancellable:
            r.status, r.cancelled_at, r.updated_at = "CANCELLED", now, now
            session.add(r)
    group.deleted_at = group.updated_at = now
    session.add(group)
    log_event(session, action="delete", info=info, actor_id=actor_id, entity_type="group",
              entity_id=group.id, details={"name": group.name, "moderation": as_admin})
    log_event(session, action="group_delete", info=info, actor_id=actor_id, entity_type="group",
              entity_id=group.id)


def owner_delete_group(session: Session, group: Group, actor_id: int, info: ClientInfo) -> None:
    delete_group(session, group, actor_id, info)
    session.commit()


# ---------- members ----------
def add_member(session: Session, group: Group, owner: User, email: str, can_create: bool,
               can_update: bool, can_assign: bool, info: ClientInfo) -> GroupMember:
    user = session.exec(select(User).where(User.email == email.strip().lower())).first()
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No user found with that email")
    if user.id == group.owner_id:
        raise _conflict("The owner is already in the group")
    member = GroupMember(group_id=group.id, user_id=user.id, can_create=can_create,
                         can_update=can_update, can_assign=can_assign)
    session.add(member)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise _conflict("This user is already a member")
    log_event(session, action="member_change", info=info, actor_id=owner.id,
              entity_type="group", entity_id=group.id,
              details={"change": "add", "user_id": user.id, "create": can_create,
                       "update": can_update, "assign": can_assign})
    session.commit()
    session.refresh(member)
    return member


def _get_member(session: Session, group_id: int, user_id: int) -> GroupMember:
    member = session.exec(select(GroupMember).where(
        GroupMember.group_id == group_id, GroupMember.user_id == user_id)).first()
    if member is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Member not found")
    return member


def update_member(session: Session, group: Group, owner: User, user_id: int, can_create: bool,
                  can_update: bool, can_assign: bool, info: ClientInfo) -> GroupMember:
    member = _get_member(session, group.id, user_id)
    member.can_create, member.can_update, member.can_assign = can_create, can_update, can_assign
    session.add(member)
    log_event(session, action="member_change", info=info, actor_id=owner.id,
              entity_type="group", entity_id=group.id,
              details={"change": "permissions", "user_id": user_id, "create": can_create,
                       "update": can_update, "assign": can_assign})
    session.commit()
    session.refresh(member)
    return member


def remove_member(session: Session, group: Group, owner: User, user_id: int,
                  info: ClientInfo) -> None:
    member = _get_member(session, group.id, user_id)
    # Items assigned to this person in the group's rentals become unassigned.
    stmt = (select(RentalItem).join(Rental, Rental.id == RentalItem.rental_id)
            .where(Rental.group_id == group.id, RentalItem.assigned_to == user_id))
    for item in session.exec(stmt).all():
        item.assigned_to = None
        session.add(item)
    session.delete(member)
    log_event(session, action="member_change", info=info, actor_id=owner.id,
              entity_type="group", entity_id=group.id,
              details={"change": "remove", "user_id": user_id})
    session.commit()


# ---------- output ----------
def _summaries(session: Session, accesses: list[GroupAccess]) -> list[GroupSummary]:
    if not accesses:
        return []
    ids = [a.group.id for a in accesses]
    counts = dict(session.exec(
        select(GroupMember.group_id, func.count()).where(col(GroupMember.group_id).in_(ids))
        .group_by(GroupMember.group_id)).all())
    owners = {u.id: u.full_name for u in session.exec(
        select(User).where(col(User.id).in_({a.group.owner_id for a in accesses}))).all()}
    return [
        GroupSummary(
            id=a.group.id, name=a.group.name, description=a.group.description,
            owner_id=a.group.owner_id, owner_name=owners.get(a.group.owner_id),
            member_count=counts.get(a.group.id, 0), my_role=a.role,
            my_permissions=MyPermissions(create=a.can_create, update=a.can_update, assign=a.can_assign),
            created_at=a.group.created_at)
        for a in accesses
    ]


def list_my_groups(session: Session, user: User) -> list[GroupSummary]:
    member_of = select(GroupMember.group_id).where(GroupMember.user_id == user.id)
    groups = session.exec(
        select(Group).where(
            col(Group.deleted_at).is_(None),
            or_(Group.owner_id == user.id, col(Group.id).in_(member_of)),
        ).order_by(Group.name)
    ).all()
    flags = {m.group_id: m for m in session.exec(
        select(GroupMember).where(GroupMember.user_id == user.id)).all()}
    accesses = []
    for g in groups:
        if g.owner_id == user.id:
            accesses.append(GroupAccess(g, True, True, True, True))
        else:
            m = flags[g.id]
            accesses.append(GroupAccess(g, False, m.can_create, m.can_update, m.can_assign))
    return _summaries(session, accesses)


def group_detail(session: Session, access: GroupAccess) -> GroupDetail:
    summary = _summaries(session, [access])[0]
    rows = session.exec(
        select(GroupMember, User).join(User, User.id == GroupMember.user_id)
        .where(GroupMember.group_id == access.group.id).order_by(User.full_name)).all()
    members = [MemberRead(user_id=u.id, full_name=u.full_name, email=u.email,
                          can_create=m.can_create, can_update=m.can_update,
                          can_assign=m.can_assign) for m, u in rows]
    return GroupDetail(**summary.model_dump(), members=members)


def member_read(session: Session, member: GroupMember) -> MemberRead:
    user = session.get(User, member.user_id)
    return MemberRead(user_id=user.id, full_name=user.full_name, email=user.email,
                      can_create=member.can_create, can_update=member.can_update,
                      can_assign=member.can_assign)
