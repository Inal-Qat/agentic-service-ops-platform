# Agentic Service Operations Automation Platform

A production-style backend system for AI-assisted customer service operations.

This project demonstrates how a service request can move through an automated backend workflow: request intake, validation, workflow processing, status transitions, audit logging, structured logs, and Prometheus-style metrics.

The current version uses deterministic placeholder extraction and rule-based workflow decisions. It is designed so real LLM extraction, validation rules, action execution, and human review can be added in later iterations.

---

## Why This Project Exists

Many companies want to automate customer service processes, but a production-ready system needs more than an AI prompt.

It needs:

* structured request intake
* reliable persistence
* status tracking
* workflow orchestration
* human review for risky cases
* audit logs
* observability
* test coverage
* clear API boundaries

This project simulates that kind of backend platform.

It is intentionally built as a backend engineering and AI platform project, not as a simple chatbot demo.

---

## Current MVP

The current MVP supports the following flow:

```text
customer support request
→ API intake
→ database persistence
→ workflow processing
→ placeholder extraction
→ validation
→ action selection
→ status update
→ audit trail
→ logs and metrics
```

Current request types:

```text
order_status
refund_request
address_change
invoice_request
complaint
```

Current workflow behavior:

| Request Type      | Selected Action         | Final Status      |
| ----------------- | ----------------------- | ----------------- |
| `order_status`    | `fetch_order`           | `action_selected` |
| `invoice_request` | `generate_invoice_copy` | `action_selected` |
| `address_change`  | `update_address`        | `action_selected` |
| `refund_request`  | `escalate_to_human`     | `awaiting_review` |
| `complaint`       | `escalate_to_human`     | `awaiting_review` |

Only requests with status `received` are processed. Already processed requests are returned unchanged to avoid duplicate workflow execution and duplicate audit events.

---

## Tech Stack

Backend:

```text
Python
FastAPI
Pydantic
SQLAlchemy
SQLite
```

Testing:

```text
pytest
FastAPI TestClient
in-memory SQLite test database
```

Observability:

```text
structured logging
Prometheus-style metrics
audit events
```

Development:

```text
Git feature branches
modular project structure
environment-based configuration
```

---

## Architecture Overview

```mermaid
flowchart LR
    Client[Client / Swagger / curl / Future Frontend]
    API[FastAPI API Layer]
    Schemas[Pydantic Schemas]
    Services[Service Layer]
    Workflow[Request Workflow]
    DB[(SQLite Database)]
    Audit[Audit Logs]
    Logs[Structured Logs]
    Metrics[Prometheus Metrics]

    Client --> API
    API --> Schemas
    API --> Services
    API --> Workflow
    Services --> DB
    Workflow --> Services
    Workflow --> DB
    Workflow --> Audit
    Services --> Audit
    API --> Logs
    Services --> Logs
    Workflow --> Logs
    Services --> Metrics
    Workflow --> Metrics
```

The project separates responsibilities into clear layers:

```text
app/api/routes
→ HTTP endpoints

app/schemas
→ API input and output validation

app/models
→ SQLAlchemy database models

app/services
→ focused business operations

app/workflows
→ end-to-end process orchestration

app/core
→ configuration, logging, metrics

app/db
→ database engine, sessions, initialization

app/utils
→ shared enums and helper functions
```

---

## Request Lifecycle

```mermaid
stateDiagram-v2
    [*] --> received
    received --> extracted: extraction_completed
    extracted --> validated: validation_completed
    validated --> action_selected: low-risk request
    validated --> awaiting_review: refund or complaint
    action_selected --> [*]
    awaiting_review --> [*]
    received --> failed: processing error
    extracted --> failed: validation error
```

The workflow is implemented in:

```text
app/workflows/request_workflow.py
```

The main workflow entry point is:

```python
process_support_request(db, support_request_id)
```

It coordinates:

```text
load request
→ placeholder extraction
→ validation
→ action selection
→ status update
→ audit event creation
→ structured logging
```

---

## API Endpoints

| Method | Endpoint                                    | Description                   |
| ------ | ------------------------------------------- | ----------------------------- |
| `GET`  | `/health`                                   | Health check                  |
| `GET`  | `/metrics`                                  | Prometheus-style metrics      |
| `POST` | `/support-requests`                         | Create a support request      |
| `GET`  | `/support-requests`                         | List support requests         |
| `GET`  | `/support-requests/{request_id}`            | Get one support request       |
| `POST` | `/support-requests/{request_id}/process`    | Trigger workflow processing   |
| `GET`  | `/support-requests/{request_id}/audit-logs` | Get audit trail for a request |

Interactive API docs are available at:

```text
http://127.0.0.1:8000/docs
```

More examples are available in:

```text
docs/api_examples.md
```

---

## Example API Flow

Start the app:

```bash
uvicorn app.main:app --reload
```

Create a support request:

```bash
curl -X POST http://127.0.0.1:8000/support-requests \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Max Müller",
    "customer_email": "max@example.com",
    "request_type": "refund_request",
    "raw_text": "I need a refund for order 12345 because the item arrived damaged."
  }'
```

Process the request:

```bash
curl -X POST http://127.0.0.1:8000/support-requests/1/process | python -m json.tool
```

Example response:

```json
{
  "id": 1,
  "customer_name": "Max Müller",
  "customer_email": "max@example.com",
  "request_type": "refund_request",
  "status": "awaiting_review",
  "confidence_score": 0.85,
  "created_at": "2026-07-10T09:41:51",
  "updated_at": "2026-07-10T09:42:10"
}
```

Check audit logs:

```bash
curl http://127.0.0.1:8000/support-requests/1/audit-logs | python -m json.tool
```

Example audit events:

```text
request_created
extraction_completed
validation_completed
human_review_required
```

Check metrics:

```bash
curl http://127.0.0.1:8000/metrics | grep support
```

---

## Observability

This project includes an observability baseline.

### Structured Logs

The application emits structured logs for important API, service, workflow, and audit events.

Example log events:

```text
support_request_created
support_request_workflow_started
support_request_extraction_completed
support_request_validation_completed
support_request_action_decision_applied
support_request_workflow_completed
support_request_workflow_skipped
audit_event_created
```

### Metrics

Application metrics are exposed through:

```text
GET /metrics
```

Example metric names:

```text
support_requests_total
support_request_processing_seconds
support_request_errors_total
support_requests_awaiting_review
support_action_executions_total
ai_extraction_confidence_score
```

These metrics are designed for Prometheus-compatible monitoring.

### Audit Events

Audit logs are stored in the database and exposed through:

```text
GET /support-requests/{request_id}/audit-logs
```

Audit logs capture business-relevant events and status transitions for a specific support request.

Technical logs explain what happened inside the application.

Audit logs explain what happened to the business object.

---

## Testing

The project includes automated tests for the core API and workflow behavior.

Tests cover:

```text
request creation
request listing
request retrieval by ID
workflow processing
audit log creation
missing request handling
invalid request type validation
```

Run tests:

```bash
pytest
```

The API tests use FastAPI `TestClient` and an isolated in-memory SQLite database, so tests do not depend on local development data.

---

## Project Structure

```text
project01-agentic-service-ops-platform/
├── app/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── workflows/
├── docs/
│   ├── api_examples.md
│   ├── architecture.md
│   ├── observability_plan.md
│   └── project_charter.md
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

---

## Local Setup

Create and activate a Python environment.

Install dependencies:

```bash
pip install -r requirements.txt
```

Create local environment file:

```bash
cp .env.example .env
```

Initialize the database:

```bash
python -m app.db.init_db
```

Run the API:

```bash
uvicorn app.main:app --reload
```

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Run tests:

```bash
pytest
```

---

## Current Limitations

This is a backend MVP, not a finished production product.

Current limitations:

```text
placeholder extraction instead of real LLM extraction
SQLite instead of PostgreSQL
synchronous workflow processing
no authentication or authorization yet
no frontend dashboard yet
no real external action execution yet
no human review UI yet
```

These limitations are intentional for the first release. The project focuses first on backend structure, workflow orchestration, auditability, and observability.

---

## Roadmap

Possible next iterations:

```text
LLM-based extraction service
business validation rules
simulated action execution
human review endpoints
Dockerfile and Docker Compose
PostgreSQL support
Prometheus and Grafana demo stack
OpenTelemetry tracing
role-based access control
frontend dashboard
```

---

## Portfolio Focus

This project is designed to demonstrate skills relevant to junior backend, AI platform, automation, and applied AI engineering roles:

```text
FastAPI backend development
Pydantic validation
SQLAlchemy persistence
workflow orchestration
service-layer design
audit logging
structured logging
Prometheus-style metrics
API testing with pytest
clean Git feature workflow
production-style project organization
```

The goal is to show how AI-assisted automation can be integrated into a reliable backend system instead of being treated as a standalone prompt or chatbot.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.