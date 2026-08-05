from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Enum as SqlEnum, Float, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.utils.enums import RequestStatus, RequestType


def enum_values(enum_class: type) -> list[str]:
    return [item.value for item in enum_class]


class SupportRequest(Base):
    __tablename__ = "support_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    customer_name: Mapped[str] = mapped_column(String(100), nullable=False)
    customer_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    raw_text: Mapped[str] = mapped_column(Text, nullable=False)

    request_type: Mapped[RequestType] = mapped_column(
        SqlEnum(
            RequestType,
            values_callable=enum_values,
            native_enum=False,
        ),
        nullable=False,
    )

    status: Mapped[RequestStatus] = mapped_column(
        SqlEnum(
            RequestStatus,
            values_callable=enum_values,
            native_enum=False,
        ),
        default=RequestStatus.RECEIVED,
        nullable=False,
    )

    extracted_data: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )