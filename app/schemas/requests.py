from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.utils.enums import RequestStatus, RequestType


class SupportRequestCreate(BaseModel):
    """
    Schema for creating a new support request.

    This represents the data a client is allowed to send.
    """

    customer_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Name of the customer submitting the request.",
    )
    customer_email: EmailStr = Field(
        ...,
        description="Customer email address.",
    )
    request_type: RequestType = Field(
        ...,
        description="Type of support request selected by the customer.",
    )
    raw_text: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Original unstructured message from the customer.",
    )


class SupportRequestResponse(BaseModel):
    """
    Schema returned after a support request is created or retrieved.

    This represents what the API sends back to the client.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    customer_email: EmailStr
    request_type: RequestType
    status: RequestStatus
    confidence_score: float | None = None
    created_at: datetime
    updated_at: datetime