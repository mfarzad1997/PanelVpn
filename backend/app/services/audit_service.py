"""Audit logging: append-only records of important operations."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def log_action(
    session: Session,
    action: str,
    target_entity: str,
    target_id: str | None = None,
    actor_id: UUID | None = None,
    metadata: str | None = None,
    correlation_id: str | None = None,
) -> AuditLog:
    """Append an immutable audit log entry (never stores secrets)."""
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        target_entity=target_entity,
        target_id=target_id,
        safe_metadata=metadata,
        correlation_id=correlation_id,
        created_at=datetime.now(timezone.utc),
    )
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


def list_audit_logs(session: Session, limit: int = 100) -> list[AuditLog]:
    """Return the most recent audit log entries, newest first."""
    return (
        session.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
