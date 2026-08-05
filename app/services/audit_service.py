from typing import Any

from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.logging import get_logger
from app.models.audit_log import AuditLog
from app.utils.enums import AuditEventType, RequestStatus


logger = get_logger(__name__)


def create_audit_event(
    db: Session,
    support_request_id: int,
    event_type: AuditEventType,
    old_status: RequestStatus | None = None,
    new_status: RequestStatus | None = None,
    details: dict[str, Any] | None = None,
    created_by: str = "system",
) -> AuditLog:
    """
    Create a business audit event for a support request.

    Audit events are stored in the database and represent important
    workflow-level changes, such as request creation, status changes,
    action execution, or human escalation.
    """

    audit_event = AuditLog(
        support_request_id=support_request_id,
        event_type=event_type,
        old_status=old_status,
        new_status=new_status,
        details=details,
        created_by=created_by,
    )

    db.add(audit_event)
    db.commit()
    db.refresh(audit_event)

    logger.info(
        "audit_event_created",
        audit_event_id=audit_event.id,
        support_request_id=support_request_id,
        event_type=event_type.value,
        old_status=old_status.value if old_status else None,
        new_status=new_status.value if new_status else None,
        created_by=created_by,
    )

    return audit_event

def list_audit_events_for_request(db: Session, support_request_id: int) -> list[AuditLog]:
    """
    Retrieve all audit events for a support request, ordered by creation time.
    """
    statement = (
        select(AuditLog).where(AuditLog.support_request_id == support_request_id).order_by(AuditLog.created_at.asc())
    )
    return list(db.scalars(statement).all())