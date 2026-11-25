"""Gear business rules and queries: catalog search, availability, admin changes."""
from datetime import date
from typing import Literal

from fastapi import HTTPException, status
from sqlmodel import Session, col, select

from app.audit.service import log_event
from app.categories.models import Category
from app.common import ClientInfo, Page, PageParams, paginate, today_shop, utcnow
from app.gear.models import GearItem
from app.gear.schemas import BookedRange, GearCreate, GearRead, GearUpdate
from app.rentals.availability import booked_items_stmt
from app.rentals.models import Rental, RentalItem

SORT_COLUMNS = {
    "name": GearItem.name,
    "daily_rate": GearItem.daily_rate,
    "created_at": GearItem.created_at,
}


def to_read(item: GearItem, category_name: str | None) -> GearRead:
    data = GearRead.model_validate(item)
    data.category_name = category_name
    return data


def get_active(session: Session, gear_id: int) -> GearItem:
    item = session.get(GearItem, gear_id)
    if item is None or not item.is_active:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Gear item not found")
    return item


def _active_category(session: Session, category_id: int) -> Category:
    category = session.get(Category, category_id)
    if category is None or not category.is_active:
        raise HTTPException(422, "Category does not exist")
    return category


def _category_name(session: Session, item: GearItem) -> str | None:
    category = session.get(Category, item.category_id)
    return category.name if category else None


# ---------- public catalog ----------
def search_gear(
    session: Session, params: PageParams, *, q: str | None, category_id: int | None,
    min_price: float | None, max_price: float | None, status_filter: str | None,
    available_from: date | None, available_to: date | None,
    sort: Literal["name", "daily_rate", "created_at"], order: Literal["asc", "desc"],
) -> Page[GearRead]:
    stmt = (
        select(GearItem, Category.name)
        .join(Category, Category.id == GearItem.category_id)
        .where(GearItem.is_active == True)  # noqa: E712
    )
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(col(GearItem.name).ilike(like) | col(GearItem.description).ilike(like))
    if category_id is not None:
        stmt = stmt.where(GearItem.category_id == category_id)
    if min_price is not None:
        stmt = stmt.where(GearItem.daily_rate >= min_price)
    if max_price is not None:
        stmt = stmt.where(GearItem.daily_rate <= max_price)
    if status_filter:
        stmt = stmt.where(GearItem.status == status_filter)
    if (available_from is None) != (available_to is None):
        raise HTTPException(422, "Give both available_from and available_to")
    if available_from and available_to:
        if available_to < available_from:
            raise HTTPException(422, "available_to cannot be before available_from")
        booked = booked_items_stmt(available_from, available_to)
        stmt = stmt.where(GearItem.status == "AVAILABLE", col(GearItem.id).not_in(booked))
    column = SORT_COLUMNS[sort]
    stmt = stmt.order_by(column.desc() if order == "desc" else column.asc(), GearItem.id)
    rows, total = paginate(session, stmt, params)
    return Page(items=[to_read(g, name) for g, name in rows], total=total,
                page=params.page, size=params.size)


def get_gear(session: Session, gear_id: int) -> GearRead:
    item = get_active(session, gear_id)
    return to_read(item, _category_name(session, item))


def booked_ranges(session: Session, gear_id: int) -> list[BookedRange]:
    """Dates on which this item is already booked (approved or issued), from today on."""
    get_active(session, gear_id)
    stmt = (
        select(Rental.start_date, Rental.end_date, Rental.status)
        .join(RentalItem, RentalItem.rental_id == Rental.id)
        .where(
            RentalItem.gear_item_id == gear_id,
            col(Rental.status).in_(("APPROVED", "ISSUED")),
            col(Rental.deleted_at).is_(None),
            Rental.end_date >= today_shop(),
        )
        .order_by(Rental.start_date)
    )
    return [BookedRange(start_date=s, end_date=e, status=st) for s, e, st in session.exec(stmt).all()]


# ---------- admin changes ----------
def create_gear(session: Session, data: GearCreate, actor_id: int, info: ClientInfo) -> GearRead:
    category = _active_category(session, data.category_id)
    item = GearItem(**data.model_dump())
    session.add(item)
    session.flush()
    log_event(session, action="gear_change", info=info, actor_id=actor_id, entity_type="gear",
              entity_id=item.id, details={"change": "create", "name": item.name})
    session.commit()
    session.refresh(item)
    return to_read(item, category.name)


def update_gear(session: Session, gear_id: int, data: GearUpdate, actor_id: int,
                info: ClientInfo) -> GearRead:
    item = get_active(session, gear_id)
    category = _active_category(session, data.category_id)
    for key, value in data.model_dump().items():
        setattr(item, key, value)
    item.updated_at = utcnow()
    session.add(item)
    log_event(session, action="gear_change", info=info, actor_id=actor_id, entity_type="gear",
              entity_id=item.id, details={"change": "update"})
    session.commit()
    session.refresh(item)
    return to_read(item, category.name)


def set_status(session: Session, gear_id: int, new_status: str, actor_id: int,
               info: ClientInfo) -> GearRead:
    item = get_active(session, gear_id)
    old = item.status
    item.status = new_status
    item.updated_at = utcnow()
    session.add(item)
    log_event(session, action="gear_change", info=info, actor_id=actor_id, entity_type="gear",
              entity_id=item.id, details={"change": "status", "from": old, "to": new_status})
    session.commit()
    session.refresh(item)
    return to_read(item, _category_name(session, item))


def deactivate_gear(session: Session, gear_id: int, actor_id: int, info: ClientInfo) -> None:
    """Gear is never hard-deleted: it is hidden and stays on existing rentals (BR-5)."""
    item = get_active(session, gear_id)
    item.is_active = False
    item.updated_at = utcnow()
    session.add(item)
    log_event(session, action="gear_change", info=info, actor_id=actor_id, entity_type="gear",
              entity_id=item.id, details={"change": "deactivate"})
    session.commit()
