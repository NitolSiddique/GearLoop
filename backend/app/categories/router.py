from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.categories import service
from app.categories.models import Category
from app.categories.schemas import CategoryCreate, CategoryRead, CategoryUpdate
from app.deps import CurrentAuth, InfoDep, SessionDep
from app.rbac import Perm, require_permission

router = APIRouter(prefix="/api/v1/categories", tags=["categories"])

# Reading categories is public; changing them needs the category:write permission (admin).
CategoryWriter = Annotated[CurrentAuth, Depends(require_permission(Perm.CATEGORY_WRITE))]


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate, session: SessionDep, auth: CategoryWriter, info: InfoDep
) -> Category:
    return service.create_category(session, data, auth.user.id, info)


@router.get("", response_model=list[CategoryRead])
def list_categories(session: SessionDep) -> list[Category]:
    return service.list_categories(session)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, session: SessionDep) -> Category:
    return service.get_active_or_404(session, category_id)


@router.put("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int, data: CategoryUpdate, session: SessionDep,
    auth: CategoryWriter, info: InfoDep,
) -> Category:
    return service.update_category(session, category_id, data, auth.user.id, info)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int, session: SessionDep, auth: CategoryWriter, info: InfoDep
) -> None:
    service.deactivate_category(session, category_id, auth.user.id, info)
