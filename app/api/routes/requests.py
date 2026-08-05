from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.db.session import get_db_session
from app.schemas.requests import SupportRequestCreate, SupportRequestResponse
from app.services.intake_service import create_support_request
from app.services.request_query_service import (
    get_support_request_by_id,
    list_support_requests,
)
from app.schemas.audit_log import AuditLogResponse
from app.services.audit_service import list_audit_events_for_request   
from app.workflows.request_workflow import (
    SupportRequestNotFoundError,
    process_support_request,
)

router = APIRouter(
    prefix="/support-requests",
    tags=["support-requests"],
)

logger = get_logger(__name__)


@router.post(
    "",
    response_model=SupportRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_support_request(
    request_data: SupportRequestCreate,
    db: Session = Depends(get_db_session),
) -> SupportRequestResponse:
    """
    Submit a new customer support request.

    This endpoint receives validated request data,
    stores the request in the database,
    records logs and metrics,
    and returns the created request.
    """
    logger.info(
        "support_request_submission_received",
        request_type=request_data.request_type.value,
    )

    return create_support_request(  # The API route delegates the real business logic to the service layer.
        db=db,                      # The service layer handles all the complex logic, database interactions, and any additional processing.
        request_data=request_data,
    )

@router.get(
    "",
    response_model=list[SupportRequestResponse],
)
def get_support_requests(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session),
) -> list[SupportRequestResponse]:
    """
    List support requests.

    Supports basic pagination using limit and offset.
    """
    logger.info(
        "support_requests_list_requested",
        limit=limit,
        offset=offset,
    )

    return list_support_requests(
        db=db,
        limit=limit,
        offset=offset,
    )

@router.post(
    "/{request_id}/process",
    response_model=SupportRequestResponse,
)
def process_request(
    request_id: int,
    db: Session = Depends(get_db_session),
) -> SupportRequestResponse:
    """
    Trigger workflow processing for a support request.

    The workflow performs placeholder extraction, validation,
    action selection, status updates, audit logging, and structured logging.
    """
    logger.info(
        "support_request_processing_requested",
        support_request_id=request_id,
    )

    try:
        return process_support_request(
            db=db,
            support_request_id=request_id,
        )
    except SupportRequestNotFoundError as exc:
        logger.warning(
            "support_request_processing_failed_not_found",
            support_request_id=request_id,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

@router.get(
    "/{request_id}",
    response_model=SupportRequestResponse,
)
def get_support_request(
    request_id: int,
    db: Session = Depends(get_db_session),
) -> SupportRequestResponse:
    """
    Retrieve a single support request by ID.
    """
    logger.info(
        "support_request_detail_requested",
        support_request_id=request_id,
    )

    support_request = get_support_request_by_id(
        db=db,
        request_id=request_id,
    )

    if support_request is None:
        logger.warning(
            "support_request_not_found",
            support_request_id=request_id,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Support request not found.",
        )

    return support_request

@router.get(
    "/{request_id}/audit-logs",  
    response_model=list[AuditLogResponse],
)
def get_support_request_audit_logs(
    request_id: int,
    db: Session = Depends(get_db_session),
) -> list[AuditLogResponse]:
    """
    Retrieve audit log events for a support request.
    """
    logger.info(
        "support_request_audit_logs_requested",
        support_request_id=request_id,
    )

    support_request = get_support_request_by_id(
        db=db,
        request_id=request_id,
    )

    if support_request is None:
        logger.warning(
            "support_request_not_found_for_audit_logs",
            support_request_id=request_id,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Support request not found.",
        )

    return list_audit_events_for_request(
        db=db,
        support_request_id=request_id,
    )
