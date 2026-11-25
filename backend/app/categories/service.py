"""Category business rules and database queries (routers stay thin)."""
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.audit.service import log_event
from app.categories.models import Category, utcnow
from app.categories.schemas import CategoryCreate, CategoryUpdate
from app.common import ClientInfo

NOT_FOUND = "Category not found"
DUPLICATE = "Category name already exists"


def get_active_or_404(session: Session, category_id: int) -> Category:
    category = session.get(Category, category_id)
    if category is None or not category.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND)
    return category


def name_taken(session: Session, name: str, exclude_id: int | None = None) -> bool:
    stmt = select(Category).where(Category.name == name)
    if exclude_id is not None:
        stmt = stmt.where(Category.id != exclude_id)
    return session.exec(stmt).first() is not None


def commit_or_409(session: Session) -> None:
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=DUPLICATE)


def list_categories(session: Session) -> list[Category]:
    stmt = select(Category).where(Category.is_active == True).order_by(Category.name)  # noqa: E712
    return list(session.exec(stmt).all())


def create_category(session: Session, data: CategoryCreate, actor_id: int,
                    info: ClientInfo) -> Category:
    if name_taken(session, data.name):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=DUPLICATE)
    category = Category(name=data.name, description=data.description)
    session.add(category)
    commit_or_409(session)
    session.refresh(category)
    log_event(session, action="category_change", info=info, actor_id=actor_id,
              entity_type="category", entity_id=category.id, details={"change": "create"})
    session.commit()
    return category


def update_category(session: Session, category_id: int, data: CategoryUpdate, actor_id: int,
                    info: ClientInfo) -> Category:
    category = get_active_or_404(session, category_id)
    if name_taken(session, data.name, exclude_id=category_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=DUPLICATE)
    category.name = data.name
    category.description = data.description
    category.updated_at = utcnow()
    session.add(category)
    commit_or_409(session)
    session.refresh(category)
    log_event(session, action="category_change", info=info, actor_id=actor_id,
              entity_type="category", entity_id=category.id, details={"change": "update"})
    session.commit()
    return category


def deactivate_category(session: Session, category_id: int, actor_id: int,
                        info: ClientInfo) -> None:
    """Soft delete: keep the row, mark it inactive."""
    category = get_active_or_404(session, category_id)
    category.is_active = False
    category.updated_at = utcnow()
    session.add(category)
    log_event(session, action="category_change", info=info, actor_id=actor_id,
              entity_type="category", entity_id=category.id, details={"change": "deactivate"})
    session.commit()
