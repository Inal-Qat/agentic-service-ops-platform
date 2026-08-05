from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.core.logging import configure_logging, get_logger
from app.api.routes.metrics import router as metrics_router
from app.api.routes.requests import router as requests_router

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    FastAPI application lifecycle handler.

    Runs startup and shutdown logic.
    """
    logger.info(
        "application_starting",
        component="app",
        service="agentic-service-ops-platform",
    )

    yield

    logger.info(
        "application_stopping",
        component="app",
        service="agentic-service-ops-platform",
    )


app = FastAPI(
    title="Agentic Service Operations Automation Platform",
    version="0.1.0",
    description=(
        "A production-style backend system for AI-assisted customer service "
        "request automation."
    ),
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(metrics_router)
app.include_router(requests_router)

@app.get("/")
def root() -> dict[str, str]:
    """
    Root endpoint.
    """
    logger.info("root_endpoint_requested", component="api")

    return {
        "message": "Agentic Service Operations Automation Platform API",
        "status": "running",
    }