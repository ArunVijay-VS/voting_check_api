"""POST /age-eligibility-checks: answers with the eligibility outcome or a refusal (API § 2–5)."""

import json
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from voting_check_api.errors import ApiError, NotValidAgeError, UnexpectedFailureError
from voting_check_api.logging_setup import CORRELATION_ID_HEADER, get_logger
from voting_check_api.schemas.age_eligibility import (
    AgeEligibilityCheckResponse,
    EligibilityMessage,
    EligibilityStatus,
)
from voting_check_api.services.age_validation import validate_entered_age

LOWEST_ELIGIBLE_AGE = 18
_MESSAGES: dict[EligibilityStatus, EligibilityMessage] = {
    EligibilityStatus.ELIGIBLE: "You are eligible to vote.",
    EligibilityStatus.NOT_ELIGIBLE: "You are not eligible to vote.",
}
# checkedAge stays out of the response until readiness F-01 is settled (api-tasks.md B03).
_HELD_BACK_FIELDS = {"checked_age"}

router = APIRouter()


def decide_eligibility(age: int) -> EligibilityStatus:
    if age >= LOWEST_ELIGIBLE_AGE:
        return EligibilityStatus.ELIGIBLE
    return EligibilityStatus.NOT_ELIGIBLE


async def _read_entered_age(request: Request) -> Any:
    """The raw enteredAge, or None when no age reached the service (missing, null, bad body)."""
    try:
        body = json.loads(await request.body())
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    if not isinstance(body, dict):
        return None
    return body.get("enteredAge")


def _validate(entered_age: Any) -> int:
    if entered_age is not None and not isinstance(entered_age, str):
        raise NotValidAgeError()
    return validate_entered_age(entered_age)


@router.post("/age-eligibility-checks", operation_id="checkAgeEligibility")
async def check_age_eligibility(request: Request) -> JSONResponse:
    correlation_id: str = request.state.correlation_id
    try:
        body = _check(await _read_entered_age(request))
    except ApiError as refusal:
        get_logger().warning(
            "Request validation refused",
            extra={"fields": {"errorCode": refusal.code.value, "field": refusal.field}},
        )
        raise
    except Exception as failure:
        get_logger().error(
            "Check failed unexpectedly",
            exc_info=failure,
            extra={"fields": {"errorCode": UnexpectedFailureError.code.value}},
        )
        raise UnexpectedFailureError() from failure
    return JSONResponse(body, headers={CORRELATION_ID_HEADER: correlation_id})


def _check(entered_age: Any) -> dict[str, Any]:
    age = _validate(entered_age)
    status = decide_eligibility(age)
    get_logger().info("Eligibility decided", extra={"fields": {"eligibilityStatus": status.value}})
    outcome = AgeEligibilityCheckResponse(
        checked_age=age, eligibility_status=status, eligibility_message=_MESSAGES[status]
    )
    return outcome.model_dump(mode="json", by_alias=True, exclude=_HELD_BACK_FIELDS)
