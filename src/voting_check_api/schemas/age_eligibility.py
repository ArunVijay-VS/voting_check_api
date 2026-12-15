"""Contract types for POST /age-eligibility-checks (contracts/openapi.yaml § components)."""

from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class ContractModel(BaseModel):
    """Python names in code, the contract's camelCase names on the wire."""

    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)


class EligibilityStatus(StrEnum):
    ELIGIBLE = "ELIGIBLE"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"


class ErrorCode(StrEnum):
    BLANK_AGE = "AEC-4001"
    NOT_VALID_AGE = "AEC-4002"
    UNEXPECTED_FAILURE = "AEC-5000"


EligibilityMessage = Literal["You are eligible to vote.", "You are not eligible to vote."]


class AgeEligibilityCheckRequest(ContractModel):
    entered_age: str | None


class AgeEligibilityCheckResponse(ContractModel):
    checked_age: int = Field(ge=1, le=120)
    eligibility_status: EligibilityStatus
    eligibility_message: EligibilityMessage


class ErrorDetail(ContractModel):
    code: ErrorCode
    message: str
    field: str | None = None
    correlation_id: str
    timestamp: datetime


class ErrorResponse(ContractModel):
    error: ErrorDetail
