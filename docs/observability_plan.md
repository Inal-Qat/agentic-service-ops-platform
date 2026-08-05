# Observability Plan

## Agentic Service Operations Automation Platform

---

## 1. Purpose

This document defines the observability strategy for the Agentic Service Operations Automation Platform.

The goal is to make the system understandable, debuggable, measurable, and production-oriented by capturing logs, metrics, traces, and business events throughout the request-processing workflow.

Observability is treated as a first-class part of the system design, not as an afterthought.

---

## 2. Observability Goals

The system should help answer questions such as:

* How many support requests are being created?
* Which request types occur most often?
* Which request types fail most often?
* How many requests are handled automatically?
* How many requests require human review?
* How long does request processing take?
* Where do failures happen in the workflow?
* Are AI extraction confidence scores low for certain request types?
* Which actions are executed most frequently?

---

## 3. Observability Signals

The project will use four main observability signals:

1. **Logs**
   Structured records of what happened in the application.

2. **Metrics**
   Numeric measurements that can be aggregated and visualized.

3. **Traces**
   Step-by-step timing information across the request workflow.

4. **Events / Audit Events**
   Business-level records of important workflow changes.

---

## 4. Logs

Logs answer the question:

> What happened?

The application should produce structured logs for important system actions.

### Example log events

* `support_request_created`
* `support_request_validation_failed`
* `support_request_processing_started`
* `support_request_processing_completed`
* `support_request_failed`
* `action_selected`
* `action_executed`
* `human_review_required`

### Recommended log fields

* `event`
* `request_id`
* `support_request_id`
* `request_type`
* `status`
* `action_type`
* `duration_ms`
* `error_message`

### Privacy note

The system should avoid logging sensitive customer content such as:

* full raw request text
* customer email addresses
* full extracted personal data

These values may be stored in the database where appropriate, but should not be widely emitted in logs.

---

## 5. Metrics

Metrics answer the question:

> How often, how many, how fast, and how bad?

The system will expose Prometheus-style metrics that can later be visualized in Grafana.

### Planned metrics

#### Request volume

```text
support_requests_total{request_type, status}
```

Counts created support requests by type and status.

#### Request processing duration

```text
support_request_processing_seconds{request_type}
```

Measures how long request processing takes.

#### Request failures

```text
support_request_errors_total{request_type, error_type}
```

Counts failures during request processing.

#### Human review queue

```text
support_requests_awaiting_review_total{request_type}
```

Tracks how many requests require human review.

#### Action executions

```text
support_action_executions_total{action_type, result}
```

Counts executed actions and their outcomes.

#### AI confidence

```text
ai_extraction_confidence_score{request_type}
```

Tracks confidence scores from AI extraction tasks.

---

## 6. Metric Label Guidelines

Metric labels should use low-cardinality values.

### Good metric labels

* `request_type`
* `status`
* `action_type`
* `result`
* `error_type`

### Avoid as metric labels

* `customer_email`
* `raw_text`
* `order_id`
* `support_request_id`
* unique request IDs

High-cardinality labels can make monitoring systems inefficient and expensive.

---

## 7. Traces

Traces answer the question:

> Where did time go during one request?

Tracing will be added later using an OpenTelemetry-ready structure.

### Planned trace flow

```text
POST /support-requests
    validate_payload
    create_support_request
    extract_structured_data
    validate_business_rules
    select_action
    execute_action
    create_audit_event
    return_response
```

Each major workflow step should become a trace span in a future version.

---

## 8. Events and Audit Trail

Events answer the question:

> Which important business event happened?

Unlike normal logs, audit events are stored in the database as part of the business record.

### Planned audit events

* `REQUEST_CREATED`
* `REQUEST_UPDATED`
* `STATUS_CHANGED`
* `EXTRACTION_COMPLETED`
* `VALIDATION_COMPLETED`
* `ACTION_SELECTED`
* `ACTION_EXECUTED`
* `HUMAN_REVIEW_REQUIRED`
* `REQUEST_RESOLVED`
* `REQUEST_FAILED`

### Audit event fields

* `id`
* `support_request_id`
* `event_type`
* `old_status`
* `new_status`
* `details`
* `created_at`
* `created_by`

---

## 9. Relationship Between Business Data and Observability

The `SupportRequest` model contains fields that are useful for observability:

* `id` for correlation
* `request_type` for grouping
* `status` for workflow monitoring
* `confidence_score` for AI quality monitoring
* `created_at` and `updated_at` for timing analysis

These fields should support logs, metrics, traces, and audit events, but sensitive values must be handled carefully.

---

## 10. Implementation Plan

### Version 1

Implement:

* structured logging
* Prometheus-style metrics
* audit log model
* audit service
* basic request lifecycle events

### Version 2

Add:

* OpenTelemetry tracing
* trace IDs in logs
* more detailed workflow spans

### Version 3

Add:

* Docker Compose monitoring stack
* Prometheus
* Grafana dashboard
* optional Loki for logs
* optional Tempo for traces

---

## 11. Portfolio Value

This observability layer demonstrates production-oriented thinking.

The project will not only show that the system works, but also that it can be monitored, debugged, and operated like a real backend service.

Key demonstrated skills:

* backend instrumentation
* structured logging
* metrics design
* workflow auditability
* monitoring-oriented system design
* production-readiness mindset

---
