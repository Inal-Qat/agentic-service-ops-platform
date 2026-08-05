# API Examples

This document shows the main API flow for the **Agentic Service Operations Automation Platform**.

The examples assume the FastAPI application is running locally:

```bash
uvicorn app.main:app --reload
```

Base URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

## 1. Health Check

Use this endpoint to confirm that the API is running.

```bash
curl http://127.0.0.1:8000/health
```

Example response:

```json
{
  "status": "ok",
  "service": "agentic-service-ops-platform"
}
```

---

## 2. Create a Support Request

Endpoint:

```http
POST /support-requests
```

Example request:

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

Example response:

```json
{
  "id": 1,
  "customer_name": "Max Müller",
  "customer_email": "max@example.com",
  "request_type": "refund_request",
  "status": "received",
  "confidence_score": null,
  "created_at": "2026-07-10T09:41:51",
  "updated_at": "2026-07-10T09:41:51"
}
```

Supported request types:

```text
order_status
refund_request
address_change
invoice_request
complaint
```

---

## 3. List Support Requests

Endpoint:

```http
GET /support-requests
```

Example request:

```bash
curl http://127.0.0.1:8000/support-requests | python -m json.tool
```

Example response:

```json
[
  {
    "id": 1,
    "customer_name": "Max Müller",
    "customer_email": "max@example.com",
    "request_type": "refund_request",
    "status": "received",
    "confidence_score": null,
    "created_at": "2026-07-10T09:41:51",
    "updated_at": "2026-07-10T09:41:51"
  }
]
```

Optional pagination parameters:

```bash
curl "http://127.0.0.1:8000/support-requests?limit=10&offset=0"
```

---

## 4. Get a Support Request by ID

Endpoint:

```http
GET /support-requests/{request_id}
```

Example request:

```bash
curl http://127.0.0.1:8000/support-requests/1 | python -m json.tool
```

Example response:

```json
{
  "id": 1,
  "customer_name": "Max Müller",
  "customer_email": "max@example.com",
  "request_type": "refund_request",
  "status": "received",
  "confidence_score": null,
  "created_at": "2026-07-10T09:41:51",
  "updated_at": "2026-07-10T09:41:51"
}
```

If the request does not exist:

```bash
curl http://127.0.0.1:8000/support-requests/999999 | python -m json.tool
```

Example response:

```json
{
  "detail": "Support request not found."
}
```

---

## 5. Process a Support Request

Endpoint:

```http
POST /support-requests/{request_id}/process
```

This endpoint triggers the request workflow.

The workflow performs:

```text
load request
→ placeholder extraction
→ validation
→ action selection
→ status update
→ audit event creation
→ structured logging
```

Example request:

```bash
curl -X POST http://127.0.0.1:8000/support-requests/1/process | python -m json.tool
```

Example response for a refund request:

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

Example response for an order status request:

```json
{
  "id": 2,
  "customer_name": "Anna Schneider",
  "customer_email": "anna@example.com",
  "request_type": "order_status",
  "status": "action_selected",
  "confidence_score": 0.85,
  "created_at": "2026-07-10T09:45:00",
  "updated_at": "2026-07-10T09:45:15"
}
```

Current workflow behavior:

| Request Type      | Selected Action         | Final Status      |
| ----------------- | ----------------------- | ----------------- |
| `order_status`    | `fetch_order`           | `action_selected` |
| `invoice_request` | `generate_invoice_copy` | `action_selected` |
| `address_change`  | `update_address`        | `action_selected` |
| `refund_request`  | `escalate_to_human`     | `awaiting_review` |
| `complaint`       | `escalate_to_human`     | `awaiting_review` |

Only requests with status `received` are processed.

If a request has already been processed, the workflow returns the existing request unchanged to avoid duplicate audit events.

---

## 6. Get Audit Logs for a Support Request

Endpoint:

```http
GET /support-requests/{request_id}/audit-logs
```

Example request:

```bash
curl http://127.0.0.1:8000/support-requests/1/audit-logs | python -m json.tool
```

Example response:

```json
[
  {
    "id": 1,
    "support_request_id": 1,
    "event_type": "request_created",
    "old_status": null,
    "new_status": "received",
    "details": {
      "request_type": "refund_request",
      "source": "api"
    },
    "created_by": "system",
    "created_at": "2026-07-10T09:41:51"
  },
  {
    "id": 2,
    "support_request_id": 1,
    "event_type": "extraction_completed",
    "old_status": "received",
    "new_status": "extracted",
    "details": {
      "confidence_score": 0.85,
      "extraction_source": "placeholder"
    },
    "created_by": "system",
    "created_at": "2026-07-10T09:42:10"
  },
  {
    "id": 3,
    "support_request_id": 1,
    "event_type": "validation_completed",
    "old_status": "extracted",
    "new_status": "validated",
    "details": {
      "validation_result": "passed"
    },
    "created_by": "system",
    "created_at": "2026-07-10T09:42:10"
  },
  {
    "id": 4,
    "support_request_id": 1,
    "event_type": "human_review_required",
    "old_status": "validated",
    "new_status": "awaiting_review",
    "details": {
      "selected_action": "escalate_to_human"
    },
    "created_by": "system",
    "created_at": "2026-07-10T09:42:10"
  }
]
```

Audit logs provide a traceable history of business events and status transitions.

---

## 7. Metrics Endpoint

Endpoint:

```http
GET /metrics
```

Example request:

```bash
curl http://127.0.0.1:8000/metrics
```

Filter for application-specific metrics:

```bash
curl http://127.0.0.1:8000/metrics | grep support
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

These metrics are designed for Prometheus-style monitoring.

---

## 8. Example End-to-End Flow

Create a request:

```bash
curl -X POST http://127.0.0.1:8000/support-requests \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Max Müller",
    "customer_email": "max@example.com",
    "request_type": "refund_request",
    "raw_text": "I need a refund for order 12345 because the item arrived damaged."
  }' | python -m json.tool
```

Process the request:

```bash
curl -X POST http://127.0.0.1:8000/support-requests/1/process | python -m json.tool
```

Check audit logs:

```bash
curl http://127.0.0.1:8000/support-requests/1/audit-logs | python -m json.tool
```

Check metrics:

```bash
curl http://127.0.0.1:8000/metrics | grep support
```

---

## 9. Validation Example

Invalid request type:

```bash
curl -X POST http://127.0.0.1:8000/support-requests \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Max Müller",
    "customer_email": "max@example.com",
    "request_type": "wrong_type",
    "raw_text": "I need help with my order."
  }' | python -m json.tool
```

Expected response:

```json
{
  "detail": [
    {
      "type": "enum",
      "loc": [
        "body",
        "request_type"
      ],
      "msg": "Input should be 'order_status', 'refund_request', 'address_change', 'invoice_request' or 'complaint'"
    }
  ]
}
```

---

## Current API Status

The current API supports the backend MVP workflow:

```text
request intake
→ persistence
→ workflow processing
→ status transitions
→ audit trail
→ structured logs
→ metrics
```

Future enhancements may include real LLM-based extraction, action execution simulation, human review endpoints, Docker deployment, and dashboarding.
