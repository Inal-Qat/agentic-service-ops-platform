from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.core.metrics import record_support_request_created
from app.models.request import SupportRequest
from app.schemas.requests import SupportRequestCreate
from app.services.audit_service import create_audit_event   
from app.utils.enums import AuditEventType


logger = get_logger(__name__)


def create_support_request(
    db: Session,
    request_data: SupportRequestCreate,
) -> SupportRequest:
    """
    Create and persist a new support request.

    This is the intake layer of the system:
    - receives validated API data
    - creates the database record
    - logs the business event
    - records a metric
    """

    support_request = SupportRequest(
        customer_name=request_data.customer_name,
        customer_email=str(request_data.customer_email),
        request_type=request_data.request_type,
        raw_text=request_data.raw_text,
    )

    db.add(support_request)
    db.commit()
    db.refresh(support_request)

    logger.info(
        "support_request_created",
        support_request_id=support_request.id,
        request_type=support_request.request_type.value,
        status=support_request.status.value,
    )

    record_support_request_created(
        request_type=support_request.request_type.value,
        status=support_request.status.value,
    )

    create_audit_event(
        db=db,
        support_request_id=support_request.id,
        event_type=AuditEventType.REQUEST_CREATED,
        new_status=support_request.status,
        details={
            "request_type": support_request.request_type.value,
            "source": "api",
        }, 
    )

    return support_request