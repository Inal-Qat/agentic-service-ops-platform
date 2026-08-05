# Architecture

This document describes the architecture of the **Agentic Service Operations Automation Platform**.

The project is a production-style backend system for AI-assisted customer service request automation. It demonstrates request intake, workflow processing, status transitions, audit logging, structured logging, and Prometheus-style metrics.

---

## High-Level Architecture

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

The system is intentionally modular so that future AI extraction, rule validation, action execution, human review, and deployment features can be added without rewriting the full application.

---

## Main Components

### API Layer

Location:

```text
app/api/routes/
```

The API layer exposes HTTP endpoints through FastAPI.

Current route modules include:

```text
health.py
metrics.py
requests.py
reviews.py
admin.py
```

The most important current routes are:

```text
GET  /health
GET  /metrics
POST /support-requests
GET  /support-requests
GET  /support-requests/{request_id}
POST /support-requests/{request_id}/process
GET  /support-requests/{request_id}/audit-logs
```

The API layer should stay thin. Its job is to receive HTTP requests, validate input through schemas, call services or workflows, and return responses.

---

### Schemas

Location:

```text
app/schemas/
```

Schemas are defined with Pydantic.

They control the shape of API input and output.

Examples:

```text
SupportRequestCreate
SupportRequestResponse
AuditLogResponse
```

Schemas answer the question:

```text
What data is allowed to enter or leave the API?
```

---

### Models

Location:

```text
app/models/
```

Models are SQLAlchemy database models.

Current core models:

```text
SupportRequest
AuditLog
```

Models answer the question:

```text
How is data stored in the database?
```

The `SupportRequest` model stores customer request data, request type, workflow status, extracted data, confidence score, and timestamps.

The `AuditLog` model stores business events and status transitions for traceability.

---

### Database Layer

Location:

```text
app/db/
```

The database layer contains:

```text
base.py
session.py
init_db.py
```

Responsibilities:

```text
define the SQLAlchemy base
create the database engine
provide database sessions
initialize database tables
```

Current local database:

```text
SQLite
```

The design keeps the database layer separated so the project can later move from SQLite to PostgreSQL with less architectural change.

---

### Service Layer

Location:

```text
app/services/
```

Services contain focused business operations.

Examples:

```text
intake_service.py
audit_service.py
request_query_service.py
```

Services answer the question:

```text
How do we perform one specific business operation?
```

Examples:

```text
create a support request
create an audit event
list audit events
retrieve support requests
```

Services are intentionally smaller than workflows.

---

### Workflow Layer

Location:

```text
app/workflows/
```

Current workflow:

```text
request_workflow.py
```

The workflow layer coordinates multiple steps into an end-to-end business process.

It answers the question:

```text
How does a request move through the full process?
```

Current workflow:

```text
received
→ extracted
→ validated
→ action_selected / awaiting_review
```

The workflow currently performs:

```text
load request
placeholder extraction
validation
action selection
status updates
audit event creation
structured logging
```

This layer is designed so placeholder extraction can later be replaced with a real LLM-based extraction service.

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

Current statuses:

```text
received
classified
extracted
validated
action_selected
executed
awaiting_review
resolved
failed
```

Not all statuses are used in the MVP yet. Some are included to support future workflow stages.

---

## Current Request-Type Behavior

| Request Type      | Current Behavior                | Final Status      |
| ----------------- | ------------------------------- | ----------------- |
| `order_status`    | Selects `fetch_order`           | `action_selected` |
| `invoice_request` | Selects `generate_invoice_copy` | `action_selected` |
| `address_change`  | Selects `update_address`        | `action_selected` |
| `refund_request`  | Escalates to human review       | `awaiting_review` |
| `complaint`       | Escalates to human review       | `awaiting_review` |

The current system uses deterministic placeholder logic. Real AI extraction and advanced rules are planned for later iterations.

---

## Observability

The project includes an observability baseline with:

```text
structured logs
Prometheus-style metrics
audit events
```

### Structured Logs

Structured logs are emitted from API routes, services, and workflows.

Examples of log events:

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

These logs make backend behavior easier to trace during development and debugging.

---

### Metrics

Metrics are exposed at:

```text
GET /metrics
```

Application-specific metrics include:

```text
support_requests_total
support_request_processing_seconds
support_request_errors_total
support_requests_awaiting_review
support_action_executions_total
ai_extraction_confidence_score
```

These metrics are designed for Prometheus-compatible monitoring.

---

### Audit Events

Audit events are stored in the database and exposed through:

```text
GET /support-requests/{request_id}/audit-logs
```

Audit logs are different from technical logs.

Technical logs help developers understand what happened inside the app.

Audit logs record business-relevant events for a specific support request.

Examples:

```text
request_created
extraction_completed
validation_completed
action_selected
human_review_required
request_failed
```

---

## Separation of Concerns

The project uses separation of concerns to keep the system maintainable.

```text
api/routes
→ HTTP endpoints

schemas
→ API validation and response shapes

models
→ database tables

services
→ focused business operations

workflows
→ end-to-end process orchestration

core
→ configuration, logging, metrics

db
→ database engine, sessions, initialization

utils
→ shared enums and helper functions
```

A practical example:

```text
POST /support-requests/{id}/process
```

The route receives the HTTP request.

The workflow coordinates extraction, validation, action selection, status updates, and audit events.

The services perform focused operations such as creating audit events.

The models persist data in the database.

---

## Why Workflows Are Separate from Services

Services and workflows both contain business logic, but they operate at different levels.

Services are focused capabilities.

Workflows coordinate multiple capabilities.

Example:

```text
audit_service.py
→ creates or lists audit events

request_workflow.py
→ coordinates the complete request-processing lifecycle
```

The workflow acts like a conductor. The services act like individual musicians.

This separation makes the project easier to extend when adding AI extraction, validation rules, action execution, or human review.

---

## Current Limitations

The current MVP intentionally keeps some areas simple:

```text
placeholder extraction instead of real LLM extraction
SQLite instead of PostgreSQL
synchronous workflow processing
no authentication yet
no frontend dashboard yet
no real external action execution yet
no human review UI yet
```

These limitations are intentional for the first backend MVP.

---

## Planned Enhancements

Possible next iterations:

```text
LLM-based extraction service
business validation rules
action execution simulation
human review endpoint
Dockerfile and Docker Compose
PostgreSQL support
Prometheus and Grafana demo stack
OpenTelemetry tracing
role-based access control
frontend dashboard
```

---

## Architecture Summary

The current architecture demonstrates a clean backend foundation:

```text
FastAPI API
→ Pydantic validation
→ SQLAlchemy persistence
→ service layer
→ workflow orchestration
→ audit trail
→ structured logs
→ Prometheus-style metrics
```

This provides a strong base for an AI-enabled service operations platform.
