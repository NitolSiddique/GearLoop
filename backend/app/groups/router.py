from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from app.common import Page, PageParams, page_params
from app.deps import AuthDep, CurrentAuth, InfoDep, SessionDep
from app.groups import service
from app.groups.schemas import (
    GroupCreate,
    GroupDetail,
    GroupSummary,
    GroupUpdate,
    MemberAdd,
    MemberRead,
    MemberUpdate,
)
from app.rbac import Perm, get_group_access, require_flag, require_owner, require_permission
from app.rentals import service as rental_service
from app.rentals.schemas import RentalCreate, RentalRead

router = APIRouter(prefix="/api/v1/groups", tags=["groups"])

GroupCreator = Annotated[CurrentAuth, Depends(require_permission(Perm.GROUP_CREATE))]
GroupReader = Annotated[CurrentAuth, Depends(require_permission(Perm.GROUP_READ_ALL))]


@router.post("", response_model=GroupDetail, status_code=status.HTTP_201_CREATED)
def create_group(data: GroupCreate, session: SessionDep, auth: GroupCreator, info: InfoDep):
    group = service.create_group(session, auth.user, data.name, data.description, info)
    return service.group_detail(session, get_group_access(session, group.id, auth.user))


@router.get("", response_model=list[GroupSummary])
def my_groups(session: SessionDep, auth: AuthDep):
    """Groups I own or belong to."""
    return service.list_my_groups(session, auth.user)


@router.get("/{group_id}", response_model=GroupDetail)
def get_group(group_id: int, session: SessionDep, auth: AuthDep):
    # Non-members get 404. Admins may look (read only) through group:read:all.
    access = get_group_access(session, group_id, auth.user, admin_read=True)
    return service.group_detail(session, access)


@router.put("/{group_id}", response_model=GroupDetail)
def rename_group(group_id: int, data: GroupUpdate, session: SessionDep,
                 auth: AuthDep, info: InfoDep):
    access = get_group_access(session, group_id, auth.user)
    require_owner(access)
    service.rename_group(session, access.group, auth.user, data.name, data.description, info)
    return service.group_detail(session, get_group_access(session, group_id, auth.user))


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(group_id: int, session: SessionDep, auth: AuthDep, info: InfoDep):
    access = get_group_access(session, group_id, auth.user)
    require_owner(access)
    service.owner_delete_group(session, access.group, auth.user.id, info)


@router.post("/{group_id}/members", response_model=MemberRead, status_code=status.HTTP_201_CREATED)
def add_member(group_id: int, data: MemberAdd, session: SessionDep, auth: AuthDep, info: InfoDep):
    access = get_group_access(session, group_id, auth.user)
    require_owner(access)
    member = service.add_member(session, access.group, auth.user, data.email, data.can_create,
                                data.can_update, data.can_assign, info)
    return service.member_read(session, member)


@router.patch("/{group_id}/members/{user_id}", response_model=MemberRead)
def update_member(group_id: int, user_id: int, data: MemberUpdate, session: SessionDep,
                  auth: AuthDep, info: InfoDep):
    access = get_group_access(session, group_id, auth.user)
    require_owner(access)
    member = service.update_member(session, access.group, auth.user, user_id, data.can_create,
                                   data.can_update, data.can_assign, info)
    return service.member_read(session, member)


@router.delete("/{group_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(group_id: int, user_id: int, session: SessionDep, auth: AuthDep, info: InfoDep):
    access = get_group_access(session, group_id, auth.user)
    require_owner(access)
    service.remove_member(session, access.group, auth.user, user_id, info)


@router.get("/{group_id}/rentals", response_model=Page[RentalRead])
def group_rentals(group_id: int, session: SessionDep, auth: AuthDep,
                  params: Annotated[PageParams, Depends(page_params)],
                  status_filter: str | None = Query(None, alias="status")):
    get_group_access(session, group_id, auth.user, admin_read=True)  # any member
    return rental_service.list_group_rentals(session, group_id, params, status_filter)


@router.post("/{group_id}/rentals", response_model=RentalRead, status_code=status.HTTP_201_CREATED)
def create_group_rental(group_id: int, data: RentalCreate, session: SessionDep,
                        auth: AuthDep, info: InfoDep):
    access = get_group_access(session, group_id, auth.user)
    require_flag(access, "create")
    rental = rental_service.create_rental(
        session, owner=auth.user, start=data.start_date, end=data.end_date,
        item_ids=data.gear_item_ids, group_id=group_id, info=info,
    )
    return rental_service.serialize_one(session, rental)
