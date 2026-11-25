"""Small helpers shared by every feature."""
import csv
import io
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Generic, TypeVar
from zoneinfo import ZoneInfo

from fastapi import Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import DateTime, func
from sqlmodel import Field, Session, select

from app.config import settings


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def as_utc(value: datetime | None) -> datetime | None:
    """SQLite returns naive datetimes; treat them as UTC so comparisons never fail."""
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def ts_field(**kwargs):
    """A timezone-aware timestamp column (timestamptz on PostgreSQL)."""
    return Field(sa_type=DateTime(timezone=True), **kwargs)


@dataclass
class ClientInfo:
    ip: str
    user_agent: str


def client_info(request: Request) -> ClientInfo:
    """IP address and browser of the caller.

    On Vercel the edge sets X-Forwarded-For, so its first entry is the client.
    """
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        ip = forwarded.split(",")[0].strip()
    else:
        ip = request.client.host if request.client else "unknown"
    agent = request.headers.get("user-agent", "")
    return ClientInfo(ip=ip[:45] or "unknown", user_agent=agent[:300])


def today_shop() -> date:
    """"Today" in the shop's timezone (SHOP_TIMEZONE), used for dates and late fees."""
    return datetime.now(ZoneInfo(settings.shop_timezone)).date()


# ---------- pagination ----------
T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int


@dataclass
class PageParams:
    page: int
    size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


def page_params(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)
) -> PageParams:
    return PageParams(page=page, size=size)


def paginate(session: Session, stmt, params: PageParams):
    """Run a select with LIMIT/OFFSET and also return the total row count."""
    total = session.exec(select(func.count()).select_from(stmt.order_by(None).subquery())).one()
    rows = session.exec(stmt.offset(params.offset).limit(params.size)).all()
    return rows, total


# ---------- CSV export ----------
MAX_EXPORT_ROWS = 50_000


def csv_safe(value) -> str:
    """Turn a value into a CSV cell. Cells that start with = + - @ would be run as formulas by
    Excel/Sheets (CSV injection), so they get a leading apostrophe."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    text = value.isoformat() if hasattr(value, "isoformat") else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def csv_response(filename: str, header: list[str], rows: Iterable[list]) -> StreamingResponse:
    def generate() -> Iterator[str]:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(header)
        yield buffer.getvalue()
        for row in rows:
            buffer.seek(0)
            buffer.truncate(0)
            writer.writerow([csv_safe(cell) for cell in row])
            yield buffer.getvalue()

    return StreamingResponse(
        generate(), media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
