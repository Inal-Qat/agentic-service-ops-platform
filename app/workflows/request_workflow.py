from typing import Any

from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.request import SupportRequest
from app.services.audit_service import create_audit_event
from app.utils.enums import (
    ActionType,
    AuditEventType,
    RequestStatus,
    RequestType,
)


logger = get_logger(__name__)


class SupportRequestNotFoundError(ValueError):
    """
    Raised when a support request cannot be found.
    """


def process_support_request(
    db: Session,
    support_request_id: int,
) -> SupportRequest:
    """
    Process a support request through the first workflow stages.

    Current v1 workflow:
    - load support request
    - extract placeholder structured data
    - validate extracted data
    - select next action
    - update request status
    - create audit events
    - return updated request

    This workflow intentionally uses deterministic placeholder logic.
    Real AI extraction and action execution will be added later.
    """

    support_request = db.get(SupportRequest, support_request_id)

    if support_request is None:
        logger.warning(
            "support_request_workflow_not_found",
            support_request_id=support_request_id,
        )
        raise SupportRequestNotFoundError(
            f"Support request with ID {support_request_id} was not found."
        )
    
    if support_request.status != RequestStatus.RECEIVED:
        logger.info(
            "support_request_workflow_skipped",
            support_request_id=support_request.id,
            request_type=support_request.request_type.value,
            status=support_request.status.value,
            reason="request_already_processed",
        )
        return support_request

    logger.info(
        "support_request_workflow_started",
        support_request_id=support_request.id,
        request_type=support_request.request_type.value,
        status=support_request.status.value,
    )

    extracted_data = extract_placeholder_data(support_request)
    update_extraction_result(
        db=db,
        support_request=support_request,
        extracted_data=extracted_data,
        confidence_score=0.85,
    )

    validate_support_request(
        db=db,
        support_request=support_request,
    )

    selected_action = select_action_for_request(support_request)

    apply_action_decision(
        db=db,
        support_request=support_request,
        selected_action=selected_action,
    )

    logger.info(
        "support_request_workflow_completed",
        support_request_id=support_request.id,
        request_type=support_request.request_type.value,
        status=support_request.status.value,
        selected_action=selected_action.value,
    )

    return support_request


def extract_placeholder_data(
    support_request: SupportRequest,
) -> dict[str, Any]:
    """
    Simulate structured extraction from raw request text.

    In a later version, this function will be replaced or supported
    by an LLM-based extraction service.
    """

    base_data: dict[str, Any] = {
        "source": "placeholder_extraction",
        "summary": support_request.raw_text[:120],
    }

    if support_request.request_type == RequestType.ORDER_STATUS:
        base_data["required_fields"] = ["order_id"]
        base_data["detected_intent"] = "customer_asks_for_order_status"

    elif support_request.request_type == RequestType.REFUND_REQUEST:
        base_data["required_fields"] = ["order_id", "refund_reason"]
        base_data["detected_intent"] = "customer_requests_refund"

    elif support_request.request_type == RequestType.ADDRESS_CHANGE:
        base_data["required_fields"] = ["new_address"]
        base_data["detected_intent"] = "customer_requests_address_change"

    elif support_request.request_type == RequestType.INVOICE_REQUEST:
        base_data["required_fields"] = ["order_id"]
        base_data["detected_intent"] = "customer_requests_invoice_copy"

    elif support_request.request_type == RequestType.COMPLAINT:
        base_data["required_fields"] = ["complaint_reason"]
        base_data["detected_intent"] = "customer_submits_complaint"

    return base_data


def update_extraction_result(
    db: Session,
    support_request: SupportRequest,
    extracted_data: dict[str, Any],
    confidence_score: float,
) -> None:
    """
    Store extracted data and move the request to EXTRACTED.
    """

    old_status = support_request.status

    support_request.extracted_data = extracted_data
    support_request.confidence_score = confidence_score
    support_request.status = RequestStatus.EXTRACTED

    db.add(support_request)
    db.commit()
    db.refresh(support_request)

    create_audit_event(
        db=db,
        support_request_id=support_request.id,
        event_type=AuditEventType.EXTRACTION_COMPLETED,
        old_status=old_status,
        new_status=support_request.status,
        details={
            "confidence_score": confidence_score,
            "extraction_source": "placeholder",
        },
    )

    logger.info(
        "support_request_extraction_completed",
        support_request_id=support_request.id,
        request_type=support_request.request_type.value,
        old_status=old_status.value,
        new_status=support_request.status.value,
        confidence_score=confidence_score,
    )


def validate_support_request(
    db: Session,
    support_request: SupportRequest,
) -> None:
    """
    Apply basic placeholder validation rules.

    In v1, validation only confirms that extracted_data exists.
    More detailed validation rules will be added later.
    """

    old_status = support_request.status

    if not support_request.extracted_data:
        support_request.status = RequestStatus.FAILED

        db.add(support_request)
        db.commit()
        db.refresh(support_request)

        create_audit_event(
            db=db,
            support_request_id=support_request.id,
            event_type=AuditEventType.REQUEST_FAILED,
            old_status=old_status,
            new_status=support_request.status,
            details={"reason": "missing_extracted_data"},
        )

        logger.error(
            "support_request_validation_failed",
            support_request_id=support_request.id,
            reason="missing_extracted_data",
        )

        return

    support_request.status = RequestStatus.VALIDATED

    db.add(support_request)
    db.commit()
    db.refresh(support_request)

    create_audit_event(
        db=db,
        support_request_id=support_request.id,
        event_type=AuditEventType.VALIDATION_COMPLETED,
        old_status=old_status,
        new_status=support_request.status,
        details={"validation_result": "passed"},
    )

    logger.info(
        "support_request_validation_completed",
        support_request_id=support_request.id,
        old_status=old_status.value,
        new_status=support_request.status.value,
    )


def select_action_for_request(
    support_request: SupportRequest,
) -> ActionType:
    """
    Select a basic next action based on request type.
    """

    action_by_request_type = {
        RequestType.ORDER_STATUS: ActionType.FETCH_ORDER,
        RequestType.REFUND_REQUEST: ActionType.ESCALATE_TO_HUMAN,
        RequestType.ADDRESS_CHANGE: ActionType.UPDATE_ADDRESS,
        RequestType.INVOICE_REQUEST: ActionType.GENERATE_INVOICE_COPY,
        RequestType.COMPLAINT: ActionType.ESCALATE_TO_HUMAN,
    }

    return action_by_request_type[support_request.request_type]


def apply_action_decision(
    db: Session,
    support_request: SupportRequest,
    selected_action: ActionType,
) -> None:
    """
    Store the result of action selection.

    Riskier request types are moved to AWAITING_REVIEW.
    Lower-risk request types are moved to ACTION_SELECTED.
    """

    old_status = support_request.status

    if selected_action == ActionType.ESCALATE_TO_HUMAN:
        support_request.status = RequestStatus.AWAITING_REVIEW
        event_type = AuditEventType.HUMAN_REVIEW_REQUIRED
    else:
        support_request.status = RequestStatus.ACTION_SELECTED
        event_type = AuditEventType.ACTION_SELECTED

    db.add(support_request)
    db.commit()
    db.refresh(support_request)

    create_audit_event(
        db=db,
        support_request_id=support_request.id,
        event_type=event_type,
        old_status=old_status,
        new_status=support_request.status,
        details={
            "selected_action": selected_action.value,
        },
    )

    logger.info(
        "support_request_action_decision_applied",
        support_request_id=support_request.id,
        request_type=support_request.request_type.value,
        selected_action=selected_action.value,
        old_status=old_status.value,
        new_status=support_request.status.value,
    )