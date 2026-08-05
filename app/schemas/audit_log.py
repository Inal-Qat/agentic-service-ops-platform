from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.utils.enums import AuditEventType, RequestStatus


class AuditLogResponse(BaseModel):
    """
    API response schema for support request audit log entries.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    support_request_id: int
    event_type: AuditEventType
    old_status: RequestStatus | None = None
    new_status: RequestStatus | None = None
    details: dict[str, Any] | None = None
    created_by: str
    created_at: datetime