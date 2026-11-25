from sqlmodel import Session

from app.audit.models import AuditLog
from app.common import ClientInfo

# Keys containing these words are never written to the log (FR-AUD-4).
_SENSITIVE = ("password", "token", "hash", "pepper", "secret")


def log_event(
    session: Session,
    *,
    action: str,
    info: ClientInfo | None = None,
    actor_id: int | None = None,
    entity_type: str | None = None,
    entity_id: int | None = None,
    success: bool = True,
    details: dict | None = None,
) -> None:
    """Add an audit row to the current transaction. The caller commits."""
    clean = {
        key: value
        for key, value in (details or {}).items()
        if not any(word in key.lower() for word in _SENSITIVE)
    }
    session.add(
        AuditLog(
            actor_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            success=success,
            ip=info.ip if info else "unknown",
            user_agent=info.user_agent if info else "",
            details=clean,
        )
    )
