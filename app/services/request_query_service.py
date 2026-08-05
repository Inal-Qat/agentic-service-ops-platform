from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.request import SupportRequest


def get_support_request_by_id(
    db: Session,
    request_id: int,
) -> SupportRequest | None:
    """
    Retrieve a single support request by ID.
    """
    return db.get(SupportRequest, request_id)


def list_support_requests(
    db: Session,
    limit: int = 50,
    offset: int = 0,
) -> list[SupportRequest]:
    """
    Retrieve support requests ordered by newest first.
    """
    statement = (
        select(SupportRequest)
        .order_by(SupportRequest.created_at.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())