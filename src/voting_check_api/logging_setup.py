"""The service's one structured logger and its log points (API § 8).

Every entry is one JSON line on the console carrying the mandatory fields. The entered age, the
checked age and request or response bodies are never passed to the logger.
"""

import json
import logging
import sys
import time
import traceback
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TextIO
from uuid import uuid4

from fastapi import Request, Response

from voting_check_api.config import Settings

LOGGER_NAME = "voting_check_api"
CORRELATION_ID_HEADER = "X-Correlation-ID"
_LEVEL_NAMES = {logging.WARNING: "WARN"}


@dataclass(frozen=True)
class _RequestContext:
    correlation_id: str
    endpoint: str
    started: float


_request_context: ContextVar[_RequestContext | None] = ContextVar("request_context", default=None)


def bind_correlation_id(request: Request) -> str:
    """Use the caller's correlation ID, or create one; kept on the request for every response."""
    correlation_id = request.headers.get(CORRELATION_ID_HEADER) or str(uuid4())
    request.state.correlation_id = correlation_id
    return correlation_id


def get_logger() -> logging.Logger:
    return logging.getLogger(LOGGER_NAME)


class JsonFormatter(logging.Formatter):
    def __init__(self, service: str, environment: str) -> None:
        super().__init__()
        self._service = service
        self._environment = environment

    def format(self, record: logging.LogRecord) -> str:
        context = _request_context.get()
        entry: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, UTC)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": _LEVEL_NAMES.get(record.levelno, record.levelname),
            "correlationId": context.correlation_id if context else None,
            "service": self._service,
            "environment": self._environment,
            "endpoint": context.endpoint if context else None,
            "statusCode": getattr(record, "status_code", None),
            "durationMs": _elapsed_ms(context) if context else None,
            "message": record.getMessage(),
        }
        entry.update(getattr(record, "fields", {}))
        if record.exc_info and record.exc_info[1] is not None:
            entry["exceptionType"] = type(record.exc_info[1]).__name__
            entry["stackTrace"] = "".join(traceback.format_exception(*record.exc_info))
        return json.dumps(entry)


def _elapsed_ms(context: _RequestContext) -> float:
    return round((time.perf_counter() - context.started) * 1000, 3)


def configure_logging(settings: Settings, stream: TextIO | None = None) -> None:
    handler = logging.StreamHandler(stream or sys.stdout)
    handler.setFormatter(JsonFormatter(settings.service_name, settings.environment))
    logger = get_logger()
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
    logger.propagate = False


async def log_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Request In and Response Out, around every request."""
    context = _RequestContext(
        correlation_id=bind_correlation_id(request),
        endpoint=f"{request.method} {request.url.path}",
        started=time.perf_counter(),
    )
    token = _request_context.set(context)
    try:
        get_logger().info(
            "Request in", extra={"fields": {"method": request.method, "path": request.url.path}}
        )
        response = await call_next(request)
        get_logger().info("Response out", extra={"status_code": response.status_code})
        return response
    finally:
        _request_context.reset(token)
