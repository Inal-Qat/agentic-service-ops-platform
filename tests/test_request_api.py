from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db_session
from app.main import app
from app.models.audit_log import AuditLog  # noqa: F401
from app.models.request import SupportRequest  # noqa: F401


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """
    Create an isolated test client with an in-memory SQLite database.

    Each test gets a fresh database schema.
    """

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db_session() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db_session] = override_get_db_session

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def valid_support_request_payload(request_type: str = "refund_request") -> dict[str, str]:
    """
    Return a valid support request payload for API tests.
    """

    return {
        "customer_name": "Max Müller",
        "customer_email": "max@example.com",
        "request_type": request_type,
        "raw_text": "I need help with order 12345 because the item arrived damaged.",
    }


def test_create_support_request(client: TestClient) -> None:
    response = client.post(
        "/support-requests",
        json=valid_support_request_payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["customer_name"] == "Max Müller"
    assert data["customer_email"] == "max@example.com"
    assert data["request_type"] == "refund_request"
    assert data["status"] == "received"
    assert data["confidence_score"] is None
    assert "created_at" in data
    assert "updated_at" in data


def test_list_support_requests(client: TestClient) -> None:
    client.post(
        "/support-requests",
        json=valid_support_request_payload(request_type="order_status"),
    )
    client.post(
        "/support-requests",
        json=valid_support_request_payload(request_type="invoice_request"),
    )

    response = client.get("/support-requests")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["request_type"] in {"order_status", "invoice_request"}
    assert data[1]["request_type"] in {"order_status", "invoice_request"}


def test_get_support_request_by_id(client: TestClient) -> None:
    create_response = client.post(
        "/support-requests",
        json=valid_support_request_payload(request_type="order_status"),
    )

    request_id = create_response.json()["id"]

    response = client.get(f"/support-requests/{request_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == request_id
    assert data["request_type"] == "order_status"
    assert data["status"] == "received"


def test_process_support_request_refund_goes_to_review(client: TestClient) -> None:
    create_response = client.post(
        "/support-requests",
        json=valid_support_request_payload(request_type="refund_request"),
    )

    request_id = create_response.json()["id"]

    process_response = client.post(f"/support-requests/{request_id}/process")

    assert process_response.status_code == 200

    data = process_response.json()

    assert data["id"] == request_id
    assert data["request_type"] == "refund_request"
    assert data["status"] == "awaiting_review"
    assert data["confidence_score"] == 0.85


def test_process_support_request_order_status_selects_action(client: TestClient) -> None:
    create_response = client.post(
        "/support-requests",
        json=valid_support_request_payload(request_type="order_status"),
    )

    request_id = create_response.json()["id"]

    process_response = client.post(f"/support-requests/{request_id}/process")

    assert process_response.status_code == 200

    data = process_response.json()

    assert data["id"] == request_id
    assert data["request_type"] == "order_status"
    assert data["status"] == "action_selected"
    assert data["confidence_score"] == 0.85


def test_audit_logs_are_created_for_processed_request(client: TestClient) -> None:
    create_response = client.post(
        "/support-requests",
        json=valid_support_request_payload(request_type="refund_request"),
    )

    request_id = create_response.json()["id"]

    client.post(f"/support-requests/{request_id}/process")

    audit_response = client.get(f"/support-requests/{request_id}/audit-logs")

    assert audit_response.status_code == 200

    audit_events = audit_response.json()
    event_types = [event["event_type"] for event in audit_events]

    assert "request_created" in event_types
    assert "extraction_completed" in event_types
    assert "validation_completed" in event_types
    assert "human_review_required" in event_types


def test_get_missing_support_request_returns_404(client: TestClient) -> None:
    response = client.get("/support-requests/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Support request not found."


def test_process_missing_support_request_returns_404(client: TestClient) -> None:
    response = client.post("/support-requests/999999/process")

    assert response.status_code == 404
    assert "was not found" in response.json()["detail"]


def test_invalid_request_type_returns_422(client: TestClient) -> None:
    payload = valid_support_request_payload()
    payload["request_type"] = "wrong_type"

    response = client.post(
        "/support-requests",
        json=payload,
    )

    assert response.status_code == 422