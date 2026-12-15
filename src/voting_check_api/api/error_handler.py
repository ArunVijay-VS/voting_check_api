"""Turns every refusal into the design's one error envelope (API § 5)."""

from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from voting_check_api.api.routes.age_eligibility_checks import (
    CORRELATION_ID_HEADER,
    bind_correlation_id,
)
from voting_check_api.errors import ApiError, UnexpectedFailureError
from voting_check_api.schemas.age_eligibility import ErrorDetail, ErrorResponse


def _now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def _error_response(request: Request, error: ApiError) -> JSONResponse:
    correlation_id = getattr(request.state, "correlation_id", None) or bind_correlation_id(request)
    body = ErrorResponse(
        error=ErrorDetail(
            code=error.code,
            message=error.message,
            field=error.field,
            correlation_id=correlation_id,
            timestamp=_now(),
        )
    )
    return JSONResponse(
        body.model_dump(mode="json", by_alias=True, exclude_none=True),
        status_code=error.status_code,
        headers={CORRELATION_ID_HEADER: correlation_id},
    )


async def handle_api_error(request: Request, error: Exception) -> JSONResponse:
    if not isinstance(error, ApiError):
        raise error
    return _error_response(request, error)


async def handle_unexpected_failure(request: Request, _error: Exception) -> JSONResponse:
    """Anything not designed for becomes AEC-5000; no internal detail reaches the caller."""
    return _error_response(request, UnexpectedFailureError())


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ApiError, handle_api_error)
    app.add_exception_handler(Exception, handle_unexpected_failure)
