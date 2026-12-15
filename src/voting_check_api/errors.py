"""The service's error catalog: every error code, its status and its message, defined once."""

from voting_check_api.schemas.age_eligibility import ErrorCode

ENTERED_AGE_FIELD = "enteredAge"


class ApiError(Exception):
    """A refusal the design names; carries what the error envelope needs."""

    code: ErrorCode
    status_code: int
    message: str
    field: str | None = None

    def __init__(self) -> None:
        super().__init__(self.code.value)


class BlankAgeError(ApiError):
    code = ErrorCode.BLANK_AGE
    status_code = 400
    message = "Please enter your age."
    field = ENTERED_AGE_FIELD


class NotValidAgeError(ApiError):
    code = ErrorCode.NOT_VALID_AGE
    status_code = 400
    message = "Please enter a valid age between 1 and 120."
    field = ENTERED_AGE_FIELD


class UnexpectedFailureError(ApiError):
    code = ErrorCode.UNEXPECTED_FAILURE
    status_code = 500
    message = "We couldn't check your eligibility right now. Please try again."
