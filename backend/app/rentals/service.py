"""Rental business rules: validation, pricing, the status machine, approval locking."""
from datetime import date
from decimal import Decimal

from fastapi import HTTPException, status
from sqlmodel import Session, col, select

from app.audit.service import log_event
from app.common import ClientInfo, Page, PageParams, paginate, today_shop, utcnow
from app.config import settings
from app.deps import CurrentAuth
from app.gear.models import GearItem
from app.rbac import Perm, find_access, group_member_ids, permissions_for, require_change
from app.groups.models import Group
from app.rentals.availability import find_overlap
from app.rentals.models import Rental, RentalItem
from app.rentals.schemas import RentalItemRead, RentalRead
from app.users.models import User

# Allowed status changes (SRS section 7). Anything else is a 409.
TRANSITIONS = {
    "PENDING": {"APPROVED", "REJECTED", "CANCELLED"},
    "APPROVED": {"ISSUED", "CANCELLED"},
    "ISSUED": {"RETURNED"},
}
OWNER_CAN_DELETE = {"PENDING", "REJECTED", "CANCELLED", "RETURNED"}


def conflict(message: str) -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, message)


def move_to(rental: Rental, new_status: str) -> None:
    if new_status not in TRANSITIONS.get(rental.status, set()):
        raise conflict(f"A {rental.status} rental cannot become {new_status}")
    rental.status = new_status
    rental.updated_at = utcnow()


# ---------- validation and pricing ----------
def rental_days(start: date, end: date) -> int:
    return (end - start).days + 1  # BR-2


def validate_dates(start: date, end: date) -> int:
    errors = []
    if start < today_shop():
        errors.append("Start date must be today or later")
    if end < start:
        errors.append("End date cannot be before the start date")
    days = rental_days(start, end)
    if end >= start and days > settings.max_rental_days:
        errors.append(f"A rental can be at most {settings.max_rental_days} days")
    if errors:
        raise HTTPException(422, "; ".join(errors))
    return days


def load_requestable_gear(session: Session, item_ids: list[int]) -> list[GearItem]:
    items = session.exec(select(GearItem).where(col(GearItem.id).in_(item_ids))).all()
    found = {g.id: g for g in items}
    missing = [i for i in item_ids if i not in found or not found[i].is_active]
    if missing:
        raise HTTPException(422,
                            f"Gear item(s) not found: {missing}")
    unavailable = [found[i].name for i in item_ids if found[i].status != "AVAILABLE"]  # BR-4
    if unavailable:
        raise conflict("Not available for rental: " + ", ".join(unavailable))
    return [found[i] for i in item_ids]


def _price(items: list[GearItem], days: int) -> tuple[Decimal, Decimal]:
    return sum((g.daily_rate for g in items), Decimal("0")) * days, \
        sum((g.deposit_amount for g in items), Decimal("0"))


def _check_free(session: Session, items: list[GearItem], start: date, end: date,
                exclude_rental_id: int | None = None) -> None:
    clash = find_overlap(session, [g.id for g in items], start, end, exclude_rental_id)
    if clash:
        names = ", ".join(g.name for g in items if g.id in clash)
        raise conflict(f"Already booked for these dates: {names}")  # BR-1


# ---------- create / update ----------
def create_rental(session: Session, *, owner: User, start: date, end: date,
                  item_ids: list[int], group_id: int | None, info: ClientInfo) -> Rental:
    days = validate_dates(start, end)
    items = load_requestable_gear(session, item_ids)
    _check_free(session, items, start, end)
    cost, deposit = _price(items, days)
    rental = Rental(owner_id=owner.id, group_id=group_id, start_date=start, end_date=end,
                    status="PENDING", total_cost=cost, total_deposit=deposit)
    session.add(rental)
    session.flush()
    for g in items:  # prices are copied so later rate changes do not alter this rental
        session.add(RentalItem(rental_id=rental.id, gear_item_id=g.id,
                               daily_rate_snapshot=g.daily_rate, deposit_snapshot=g.deposit_amount))
    log_event(session, action="rental_create", info=info, actor_id=owner.id,
              entity_type="rental", entity_id=rental.id,
              details={"group_id": group_id, "items": item_ids})
    session.commit()
    session.refresh(rental)
    return rental


def update_rental(session: Session, rental: Rental, *, actor: User, start: date, end: date,
                  item_ids: list[int], info: ClientInfo) -> Rental:
    if rental.status != "PENDING":
        raise conflict("Only a pending rental can be edited")
    days = validate_dates(start, end)
    items = load_requestable_gear(session, item_ids)
    _check_free(session, items, start, end, exclude_rental_id=rental.id)
    for old in session.exec(select(RentalItem).where(RentalItem.rental_id == rental.id)).all():
        session.delete(old)
    session.flush()
    for g in items:
        session.add(RentalItem(rental_id=rental.id, gear_item_id=g.id,
                               daily_rate_snapshot=g.daily_rate, deposit_snapshot=g.deposit_amount))
    rental.start_date, rental.end_date = start, end
    rental.total_cost, rental.total_deposit = _price(items, days)
    rental.updated_at = utcnow()
    session.add(rental)
    log_event(session, action="rental_update", info=info, actor_id=actor.id,
              entity_type="rental", entity_id=rental.id)
    session.commit()
    session.refresh(rental)
    return rental


# ---------- cancel / delete ----------
def cancel_rental(session: Session, rental: Rental, auth: CurrentAuth, info: ClientInfo) -> Rental:
    user = auth.user
    if Perm.RENTAL_CANCEL_ANY not in permissions_for(user.role):
        require_change(session, rental, user, "update")
    if rental.status not in ("PENDING", "APPROVED"):
        raise conflict(f"A {rental.status} rental cannot be cancelled")
    move_to(rental, "CANCELLED")
    rental.cancelled_at = utcnow()
    session.add(rental)
    log_event(session, action="rental_cancel", info=info, actor_id=user.id,
              entity_type="rental", entity_id=rental.id)
    session.commit()
    session.refresh(rental)
    return rental


def delete_own_rental(session: Session, rental: Rental, user: User, info: ClientInfo) -> None:
    if rental.owner_id != user.id:  # only the owner removes it from their history
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the owner can delete this rental")
    if rental.status not in OWNER_CAN_DELETE:
        raise conflict("Cancel or return the rental before deleting it")
    soft_delete(session, rental, user.id, info)
    session.commit()


def soft_delete(session: Session, rental: Rental, actor_id: int, info: ClientInfo) -> None:
    """Soft delete (BR-5). Caller commits."""
    rental.deleted_at = utcnow()
    rental.deleted_by = actor_id
    session.add(rental)
    log_event(session, action="delete", info=info, actor_id=actor_id, entity_type="rental",
              entity_id=rental.id, details={"status": rental.status})


# ---------- admin lifecycle ----------
def _rental_items(session: Session, rental_id: int) -> list[RentalItem]:
    return list(session.exec(select(RentalItem).where(RentalItem.rental_id == rental_id)).all())


def approve(session: Session, rental: Rental, admin: User, info: ClientInfo) -> Rental:
    if rental.owner_id == admin.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You cannot approve your own rental")
    if rental.status != "PENDING":
        raise conflict(f"A {rental.status} rental cannot become APPROVED")
    if rental.start_date < today_shop():
        raise conflict("The start date has already passed")
    ids = [i.gear_item_id for i in _rental_items(session, rental.id)]
    # Lock the gear rows (ordered by id, to avoid deadlocks) so two admins cannot approve
    # conflicting rentals at the same moment. SQLite ignores FOR UPDATE; PostgreSQL honours it.
    gear = session.exec(
        select(GearItem).where(col(GearItem.id).in_(ids)).order_by(GearItem.id).with_for_update()
    ).all()
    bad = [g.name for g in gear if g.status != "AVAILABLE" or not g.is_active]
    if bad:
        raise conflict("Not available for rental: " + ", ".join(bad))
    _check_free(session, list(gear), rental.start_date, rental.end_date, exclude_rental_id=rental.id)
    move_to(rental, "APPROVED")
    rental.approved_by = admin.id
    session.add(rental)
    log_event(session, action="rental_approve", info=info, actor_id=admin.id,
              entity_type="rental", entity_id=rental.id)
    session.commit()
    session.refresh(rental)
    return rental


def reject(session: Session, rental: Rental, admin: User, reason: str, info: ClientInfo) -> Rental:
    if rental.owner_id == admin.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You cannot reject your own rental")
    move_to(rental, "REJECTED")
    rental.rejection_reason = reason
    session.add(rental)
    log_event(session, action="rental_reject", info=info, actor_id=admin.id,
              entity_type="rental", entity_id=rental.id, details={"reason": reason})
    session.commit()
    session.refresh(rental)
    return rental


def issue(session: Session, rental: Rental, admin: User, notes: str | None,
          deposit_received: bool, info: ClientInfo) -> Rental:
    move_to(rental, "ISSUED")
    rental.issue_notes = notes
    rental.deposit_received = deposit_received
    rental.issued_by = admin.id
    rental.issued_at = utcnow()
    session.add(rental)
    log_event(session, action="rental_issue", info=info, actor_id=admin.id,
              entity_type="rental", entity_id=rental.id,
              details={"deposit_received": deposit_received})
    session.commit()
    session.refresh(rental)
    return rental


def mark_returned(session: Session, rental: Rental, admin: User, return_date: date | None,
                  notes: str | None, info: ClientInfo) -> Rental:
    returned_on = return_date or today_shop()
    if returned_on > today_shop():
        raise HTTPException(422, "Return date cannot be in the future")
    move_to(rental, "RETURNED")
    late_days = max(0, (returned_on - rental.end_date).days)  # BR-3
    rental.late_fee = Decimal(str(settings.late_fee_per_day)) * late_days
    rental.return_notes = notes
    rental.returned_by = admin.id
    rental.returned_at = utcnow()
    session.add(rental)
    log_event(session, action="rental_return", info=info, actor_id=admin.id,
              entity_type="rental", entity_id=rental.id,
              details={"late_days": late_days, "late_fee": float(rental.late_fee)})
    session.commit()
    session.refresh(rental)
    return rental


# ---------- group assignments ----------
def assign_items(session: Session, rental: Rental, user: User,
                 assignments: list[tuple[int, int | None]], info: ClientInfo) -> Rental:
    if rental.group_id is None:
        raise conflict("Only group rentals can have assignments")
    access = find_access(session, rental.group_id, user)
    if access is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Rental not found")
    if not access.can_assign:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Requires the 'assign' permission in this group")
    if rental.status not in ("PENDING", "APPROVED", "ISSUED"):
        raise conflict(f"A {rental.status} rental cannot be changed")
    members = group_member_ids(session, rental.group_id)
    by_gear = {i.gear_item_id: i for i in _rental_items(session, rental.id)}
    for gear_id, assignee in assignments:
        if gear_id not in by_gear:
            raise HTTPException(422,
                                f"Gear item {gear_id} is not part of this rental")
        if assignee is not None and assignee not in members:
            raise HTTPException(422,
                                f"User {assignee} is not in this group")
    for gear_id, assignee in assignments:
        by_gear[gear_id].assigned_to = assignee
        session.add(by_gear[gear_id])
    rental.updated_at = utcnow()
    session.add(rental)
    log_event(session, action="rental_assign", info=info, actor_id=user.id,
              entity_type="rental", entity_id=rental.id,
              details={"assignments": [{"gear": g, "user": u} for g, u in assignments]})
    session.commit()
    session.refresh(rental)
    return rental


# ---------- output ----------
def is_overdue(rental: Rental) -> bool:
    return rental.status == "ISSUED" and today_shop() > rental.end_date


def serialize_rentals(session: Session, rentals: list[Rental]) -> list[RentalRead]:
    """Build API objects for several rentals with a handful of queries (no N+1)."""
    if not rentals:
        return []
    ids = [r.id for r in rentals]
    item_rows = session.exec(
        select(RentalItem, GearItem.name)
        .join(GearItem, GearItem.id == RentalItem.gear_item_id)
        .where(col(RentalItem.rental_id).in_(ids))
        .order_by(RentalItem.id)
    ).all()
    user_ids = {r.owner_id for r in rentals} | {i.assigned_to for i, _ in item_rows if i.assigned_to}
    names = {u.id: u.full_name for u in session.exec(select(User).where(col(User.id).in_(user_ids))).all()}
    group_ids = {r.group_id for r in rentals if r.group_id}
    groups = {g.id: g.name for g in session.exec(select(Group).where(col(Group.id).in_(group_ids))).all()} \
        if group_ids else {}
    items: dict[int, list[RentalItemRead]] = {}
    for item, gear_name in item_rows:
        items.setdefault(item.rental_id, []).append(RentalItemRead(
            gear_item_id=item.gear_item_id, name=gear_name,
            daily_rate=float(item.daily_rate_snapshot), deposit=float(item.deposit_snapshot),
            assigned_to=item.assigned_to, assigned_to_name=names.get(item.assigned_to)))
    return [
        RentalRead(
            id=r.id, owner_id=r.owner_id, owner_name=names.get(r.owner_id), group_id=r.group_id,
            group_name=groups.get(r.group_id), start_date=r.start_date, end_date=r.end_date,
            days=rental_days(r.start_date, r.end_date), status=r.status, is_overdue=is_overdue(r),
            total_cost=float(r.total_cost), total_deposit=float(r.total_deposit),
            deposit_received=r.deposit_received, late_fee=float(r.late_fee),
            rejection_reason=r.rejection_reason, issue_notes=r.issue_notes,
            return_notes=r.return_notes, items=items.get(r.id, []), created_at=r.created_at,
            issued_at=r.issued_at, returned_at=r.returned_at, cancelled_at=r.cancelled_at)
        for r in rentals
    ]


def serialize_one(session: Session, rental: Rental) -> RentalRead:
    return serialize_rentals(session, [rental])[0]


# ---------- list queries (used by the routers) ----------
def _page(session: Session, stmt, params: PageParams) -> Page[RentalRead]:
    rows, total = paginate(session, stmt, params)
    return Page(items=serialize_rentals(session, list(rows)), total=total,
                page=params.page, size=params.size)


def _newest_first(stmt):
    return stmt.order_by(Rental.created_at.desc(), Rental.id.desc())


def list_my_rentals(session: Session, user: User, params: PageParams,
                    status_filter: str | None) -> Page[RentalRead]:
    """Rentals I created (personal and group). Other people's records never appear."""
    stmt = select(Rental).where(Rental.owner_id == user.id, col(Rental.deleted_at).is_(None))
    if status_filter:
        stmt = stmt.where(Rental.status == status_filter)
    return _page(session, _newest_first(stmt), params)


def list_overdue(session: Session, params: PageParams) -> Page[RentalRead]:
    stmt = select(Rental).where(
        Rental.status == "ISSUED", Rental.end_date < today_shop(), col(Rental.deleted_at).is_(None)
    ).order_by(Rental.end_date)
    return _page(session, stmt, params)


def all_rentals_stmt(
    *, status_filter: str | None = None, start_from: date | None = None,
    end_to: date | None = None, owner_id: int | None = None, group_id: int | None = None,
    q: str | None = None,
):
    """The filtered query behind the admin rental list AND the rentals CSV export."""
    stmt = select(Rental).where(col(Rental.deleted_at).is_(None))
    if status_filter:
        stmt = stmt.where(Rental.status == status_filter)
    if start_from:
        stmt = stmt.where(Rental.end_date >= start_from)
    if end_to:
        stmt = stmt.where(Rental.start_date <= end_to)
    if owner_id:
        stmt = stmt.where(Rental.owner_id == owner_id)
    if group_id:
        stmt = stmt.where(Rental.group_id == group_id)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.join(User, User.id == Rental.owner_id).where(
            col(User.full_name).ilike(like) | col(User.email).ilike(like)
        )
    return _newest_first(stmt)


def list_all_rentals(session: Session, params: PageParams, **filters) -> Page[RentalRead]:
    return _page(session, all_rentals_stmt(**filters), params)


def list_group_rentals(session: Session, group_id: int, params: PageParams,
                       status_filter: str | None) -> Page[RentalRead]:
    stmt = select(Rental).where(Rental.group_id == group_id, col(Rental.deleted_at).is_(None))
    if status_filter:
        stmt = stmt.where(Rental.status == status_filter)
    return _page(session, _newest_first(stmt), params)
