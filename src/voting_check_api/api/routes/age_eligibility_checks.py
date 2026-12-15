"""POST /age-eligibility-checks: answers with the eligibility outcome or a refusal (API § 2–5)."""

import json
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from voting_check_api.errors import NotValidAgeError
from voting_check_api.schemas.age_eligibility import (
    AgeEligibilityCheckResponse,
    EligibilityMessage,
    EligibilityStatus,
)
from voting_check_api.services.age_validation import validate_entered_age

CORRELATION_ID_HEADER = "X-Correlation-ID"
LOWEST_ELIGIBLE_AGE = 18
_MESSAGES: dict[EligibilityStatus, EligibilityMessage] = {
    EligibilityStatus.ELIGIBLE: "You are eligible to vote.",
    EligibilityStatus.NOT_ELIGIBLE: "You are not eligible to vote.",
}
# checkedAge stays out of the response until readiness F-01 is settled (api-tasks.md B03).
_HELD_BACK_FIELDS = {"checked_age"}

router = APIRouter()


def bind_correlation_id(request: Request) -> str:
    """Use the caller's correlation ID, or create one; kept on the request for every response."""
    correlation_id = request.headers.get(CORRELATION_ID_HEADER) or str(uuid4())
    request.state.correlation_id = correlation_id
    return correlation_id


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


@router.post("/age-eligibility-checks", operation_id="checkAgeEligibility")
async def check_age_eligibility(request: Request) -> JSONResponse:
    correlation_id = bind_correlation_id(request)
    entered_age = await _read_entered_age(request)
    if entered_age is not None and not isinstance(entered_age, str):
        raise NotValidAgeError()
    age = validate_entered_age(entered_age)
    status = decide_eligibility(age)
    outcome = AgeEligibilityCheckResponse(
        checked_age=age, eligibility_status=status, eligibility_message=_MESSAGES[status]
    )
    return JSONResponse(
        outcome.model_dump(mode="json", by_alias=True, exclude=_HELD_BACK_FIELDS),
        headers={CORRELATION_ID_HEADER: correlation_id},
    )
