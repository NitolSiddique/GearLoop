"""The one place that decides whether gear is free for a date range (BR-1)."""
from datetime import date

from sqlmodel import Session, col, select

from app.rentals.models import Rental, RentalItem

BLOCKING_STATUSES = ("APPROVED", "ISSUED")


def booked_items_stmt(start: date, end: date, exclude_rental_id: int | None = None):
    """Select the gear ids that are in an APPROVED/ISSUED rental overlapping [start, end].

    Two ranges overlap when a.start <= b.end and a.end >= b.start.
    """
    stmt = (
        select(RentalItem.gear_item_id)
        .join(Rental, Rental.id == RentalItem.rental_id)
        .where(
            col(Rental.status).in_(BLOCKING_STATUSES),
            col(Rental.deleted_at).is_(None),
            Rental.start_date <= end,
            Rental.end_date >= start,
        )
    )
    if exclude_rental_id is not None:
        stmt = stmt.where(Rental.id != exclude_rental_id)
    return stmt


def find_overlap(
    session: Session,
    item_ids: list[int],
    start: date,
    end: date,
    exclude_rental_id: int | None = None,
) -> set[int]:
    stmt = booked_items_stmt(start, end, exclude_rental_id).where(
        col(RentalItem.gear_item_id).in_(item_ids)
    )
    return set(session.exec(stmt).all())
