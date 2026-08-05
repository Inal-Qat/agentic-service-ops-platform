from prometheus_client import Counter, Gauge, Histogram


support_requests_total = Counter(
    "support_requests_total",
    "Total number of support requests created.",
    ["request_type", "status"],
)

support_request_processing_seconds = Histogram(
    "support_request_processing_seconds",
    "Time spent processing support requests.",
    ["request_type"],
)

support_request_errors_total = Counter(
    "support_request_errors_total",
    "Total number of support request processing errors.",
    ["request_type", "error_type"],
)

support_requests_awaiting_review = Gauge(
    "support_requests_awaiting_review",
    "Number of support requests currently awaiting human review.",
    ["request_type"],
)

support_action_executions_total = Counter(
    "support_action_executions_total",
    "Total number of support actions executed.",
    ["action_type", "result"],
)

ai_extraction_confidence_score = Histogram(
    "ai_extraction_confidence_score",
    "AI extraction confidence score distribution.",
    ["request_type"],
    buckets=(0.0, 0.25, 0.5, 0.7, 0.85, 0.95, 1.0),
)


def record_support_request_created(request_type: str, status: str) -> None:
    support_requests_total.labels(
        request_type=request_type,
        status=status,
    ).inc()


def record_support_request_error(request_type: str, error_type: str) -> None:
    support_request_errors_total.labels(
        request_type=request_type,
        error_type=error_type,
    ).inc()


def record_action_execution(action_type: str, result: str) -> None:
    support_action_executions_total.labels(
        action_type=action_type,
        result=result,
    ).inc()


def observe_ai_confidence(request_type: str, confidence_score: float) -> None:
    ai_extraction_confidence_score.labels(
        request_type=request_type,
    ).observe(confidence_score)


def set_awaiting_review_count(request_type: str, count: int) -> None:
    support_requests_awaiting_review.labels(
        request_type=request_type,
    ).set(count)