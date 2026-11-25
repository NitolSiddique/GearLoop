from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from app.common import Page, PageParams, page_params
from app.deps import CurrentAuth, InfoDep, SessionDep
from app.rbac import Perm, get_visible_rental, require_change, require_permission
from app.rentals import service
from app.rentals.schemas import (
    AssignRequest,
    IssueRequest,
    RejectRequest,
    RentalCreate,
    RentalRead,
    RentalUpdate,
    ReturnRequest,
)

router = APIRouter(prefix="/api/v1/rentals", tags=["rentals"])

RentalStatus = Literal["PENDING", "APPROVED", "REJECTED", "ISSUED", "RETURNED", "CANCELLED"]


def _perm(permission: str):
    return Annotated[CurrentAuth, Depends(require_permission(permission))]


Creator = _perm(Perm.RENTAL_CREATE)
Reader = _perm(Perm.RENTAL_READ_OWN)
Updater = _perm(Perm.RENTAL_UPDATE_OWN)
Canceller = _perm(Perm.RENTAL_CANCEL_OWN)
Deleter = _perm(Perm.RENTAL_DELETE_OWN)
AllReader = _perm(Perm.RENTAL_READ_ALL)
Approver = _perm(Perm.RENTAL_APPROVE)
Issuer = _perm(Perm.RENTAL_ISSUE)
Returner = _perm(Perm.RENTAL_RETURN)


def _out(session, rental):
    return service.serialize_one(session, rental)


@router.post("", response_model=RentalRead, status_code=status.HTTP_201_CREATED)
def create_rental(data: RentalCreate, session: SessionDep, auth: Creator, info: InfoDep):
    rental = service.create_rental(
        session, owner=auth.user, start=data.start_date, end=data.end_date,
        item_ids=data.gear_item_ids, group_id=None, info=info,
    )
    return _out(session, rental)


# NOTE: fixed paths (/me, /overdue) are declared before /{rental_id} so they are not read as ids.
@router.get("/me", response_model=Page[RentalRead])
def my_rentals(
    session: SessionDep, auth: Reader,
    params: Annotated[PageParams, Depends(page_params)],
    status_filter: RentalStatus | None = Query(None, alias="status"),
):
    return service.list_my_rentals(session, auth.user, params, status_filter)


@router.get("/overdue", response_model=Page[RentalRead])
def overdue_rentals(session: SessionDep, auth: AllReader,
                    params: Annotated[PageParams, Depends(page_params)]):
    return service.list_overdue(session, params)


@router.get("", response_model=Page[RentalRead])
def list_all_rentals(
    session: SessionDep, auth: AllReader,
    params: Annotated[PageParams, Depends(page_params)],
    status_filter: RentalStatus | None = Query(None, alias="status"),
    start_from: date | None = None,
    end_to: date | None = None,
    owner_id: int | None = None,
    group_id: int | None = None,
    q: str | None = Query(None, max_length=100),
):
    return service.list_all_rentals(
        session, params, status_filter=status_filter, start_from=start_from, end_to=end_to,
        owner_id=owner_id, group_id=group_id, q=q,
    )


@router.get("/{rental_id}", response_model=RentalRead)
def get_rental(rental_id: int, session: SessionDep, auth: Reader):
    return _out(session, get_visible_rental(session, rental_id, auth))


@router.put("/{rental_id}", response_model=RentalRead)
def update_rental(rental_id: int, data: RentalUpdate, session: SessionDep,
                  auth: Updater, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    require_change(session, rental, auth.user, "update")
    rental = service.update_rental(
        session, rental, actor=auth.user, start=data.start_date, end=data.end_date,
        item_ids=data.gear_item_ids, info=info,
    )
    return _out(session, rental)


@router.post("/{rental_id}/cancel", response_model=RentalRead)
def cancel_rental(rental_id: int, session: SessionDep, auth: Canceller, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    return _out(session, service.cancel_rental(session, rental, auth, info))


@router.delete("/{rental_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rental(rental_id: int, session: SessionDep, auth: Deleter, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    service.delete_own_rental(session, rental, auth.user, info)


@router.post("/{rental_id}/approve", response_model=RentalRead)
def approve_rental(rental_id: int, session: SessionDep, auth: Approver, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    return _out(session, service.approve(session, rental, auth.user, info))


@router.post("/{rental_id}/reject", response_model=RentalRead)
def reject_rental(rental_id: int, data: RejectRequest, session: SessionDep,
                  auth: Approver, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    return _out(session, service.reject(session, rental, auth.user, data.reason, info))


@router.post("/{rental_id}/issue", response_model=RentalRead)
def issue_rental(rental_id: int, data: IssueRequest, session: SessionDep,
                 auth: Issuer, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    return _out(session, service.issue(session, rental, auth.user, data.notes,
                                       data.deposit_received, info))


@router.post("/{rental_id}/return", response_model=RentalRead)
def return_rental(rental_id: int, data: ReturnRequest, session: SessionDep,
                  auth: Returner, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    return _out(session, service.mark_returned(session, rental, auth.user, data.return_date,
                                               data.notes, info))


@router.put("/{rental_id}/assignments", response_model=RentalRead)
def assign_rental_items(rental_id: int, data: AssignRequest, session: SessionDep,
                        auth: Reader, info: InfoDep):
    rental = get_visible_rental(session, rental_id, auth)
    pairs = [(a.gear_item_id, a.user_id) for a in data.assignments]
    return _out(session, service.assign_items(session, rental, auth.user, pairs, info))
