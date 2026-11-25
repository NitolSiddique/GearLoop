from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status

from app.common import Page, PageParams, page_params
from app.deps import CurrentAuth, InfoDep, SessionDep
from app.gear import service
from app.gear.schemas import (
    BookedRange,
    GearCreate,
    GearRead,
    GearStatusUpdate,
    GearUpdate,
)
from app.rbac import Perm, require_permission

router = APIRouter(prefix="/api/v1/gear", tags=["gear"])

GearWriter = Annotated[CurrentAuth, Depends(require_permission(Perm.GEAR_WRITE))]


# ---------- public ----------
@router.get("", response_model=Page[GearRead])
def list_gear(
    session: SessionDep,
    params: Annotated[PageParams, Depends(page_params)],
    q: str | None = Query(None, max_length=100),
    category_id: int | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    status_filter: Literal["AVAILABLE", "MAINTENANCE", "RETIRED"] | None = Query(None, alias="status"),
    available_from: date | None = None,
    available_to: date | None = None,
    sort: Literal["name", "daily_rate", "created_at"] = "name",
    order: Literal["asc", "desc"] = "asc",
):
    return service.search_gear(
        session, params, q=q, category_id=category_id, min_price=min_price,
        max_price=max_price, status_filter=status_filter, available_from=available_from,
        available_to=available_to, sort=sort, order=order,
    )


@router.get("/{gear_id}", response_model=GearRead)
def get_gear(gear_id: int, session: SessionDep):
    return service.get_gear(session, gear_id)


@router.get("/{gear_id}/availability", response_model=list[BookedRange])
def gear_availability(gear_id: int, session: SessionDep):
    return service.booked_ranges(session, gear_id)


# ---------- admin (gear:write) ----------
@router.post("", response_model=GearRead, status_code=status.HTTP_201_CREATED)
def create_gear(data: GearCreate, session: SessionDep, auth: GearWriter, info: InfoDep):
    return service.create_gear(session, data, auth.user.id, info)


@router.put("/{gear_id}", response_model=GearRead)
def update_gear(gear_id: int, data: GearUpdate, session: SessionDep,
                auth: GearWriter, info: InfoDep):
    return service.update_gear(session, gear_id, data, auth.user.id, info)


@router.patch("/{gear_id}/status", response_model=GearRead)
def update_gear_status(gear_id: int, data: GearStatusUpdate, session: SessionDep,
                       auth: GearWriter, info: InfoDep):
    return service.set_status(session, gear_id, data.status, auth.user.id, info)


@router.delete("/{gear_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_gear(gear_id: int, session: SessionDep, auth: GearWriter, info: InfoDep):
    service.deactivate_gear(session, gear_id, auth.user.id, info)
