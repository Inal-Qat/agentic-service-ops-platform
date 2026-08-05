from fastapi import APIRouter

from app.core.logging import get_logger

router = APIRouter(prefix="/health", tags=["health"])

logger = get_logger(__name__)


@router.get("")
def health_check() -> dict[str, str]:
    """
    Basic health endpoint.

    Used to verify that the API service is running.
    """
    logger.info("health_check_requested", component="api")

    return {
        "status": "ok",
        "service": "agentic-service-ops-platform",
    }