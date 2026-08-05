from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.utils.enums import AuditEventType, RequestStatus


def enum_values(enum_class: type) -> list[str]:
    return [item.value for item in enum_class]


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    support_request_id: Mapped[int] = mapped_column(
        ForeignKey("support_requests.id"),
        nullable=False,
        index=True,
    )

    event_type: Mapped[AuditEventType] = mapped_column(
        SqlEnum(
            AuditEventType,
            values_callable=enum_values,
            native_enum=False,
        ),
        nullable=False,
        index=True,
    )

    old_status: Mapped[RequestStatus | None] = mapped_column(
        SqlEnum(
            RequestStatus,
            values_callable=enum_values,
            native_enum=False,
        ),
        nullable=True,
    )

    new_status: Mapped[RequestStatus | None] = mapped_column(
        SqlEnum(
            RequestStatus,
            values_callable=enum_values,
            native_enum=False,
        ),
        nullable=True,
    )

    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    created_by: Mapped[str] = mapped_column(
        String(100),
        default="system",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )