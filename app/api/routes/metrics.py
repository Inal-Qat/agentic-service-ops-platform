from fastapi import APIRouter, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.core import metrics as app_metrics  # noqa: F401
from app.core.logging import get_logger

router = APIRouter(tags=["metrics"])

logger = get_logger(__name__)


@router.get("/metrics")
def metrics() -> Response:
    """
    Expose Prometheus-compatible metrics.
    """
    logger.info("metrics_requested", component="observability")

    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )