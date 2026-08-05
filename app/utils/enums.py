from enum import Enum


class RequestType(str, Enum):
    ORDER_STATUS = "order_status"
    REFUND_REQUEST = "refund_request"
    ADDRESS_CHANGE = "address_change"
    INVOICE_REQUEST = "invoice_request"
    COMPLAINT = "complaint"


class RequestStatus(str, Enum):
    RECEIVED = "received"
    CLASSIFIED = "classified"
    EXTRACTED = "extracted"
    VALIDATED = "validated"
    ACTION_SELECTED = "action_selected"
    EXECUTED = "executed"
    AWAITING_REVIEW = "awaiting_review"
    RESOLVED = "resolved"
    FAILED = "failed"


class UserRole(str, Enum):
    ADMIN = "admin"
    AGENT = "agent"


class ActionType(str, Enum):
    FETCH_ORDER = "fetch_order"
    CREATE_REFUND_CASE = "create_refund_case"
    UPDATE_ADDRESS = "update_address"
    GENERATE_INVOICE_COPY = "generate_invoice_copy"
    ESCALATE_TO_HUMAN = "escalate_to_human"


class AuditEventType(str, Enum):
    REQUEST_CREATED = "request_created"
    REQUEST_UPDATED = "request_updated"
    STATUS_CHANGED = "status_changed"
    EXTRACTION_COMPLETED = "extraction_completed"
    VALIDATION_COMPLETED = "validation_completed"
    ACTION_SELECTED = "action_selected"
    ACTION_EXECUTED = "action_executed"
    HUMAN_REVIEW_REQUIRED = "human_review_required"
    REQUEST_RESOLVED = "request_resolved"
    REQUEST_FAILED = "request_failed"