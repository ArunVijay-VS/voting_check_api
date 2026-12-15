from voting_check_api.errors import BlankAgeError, NotValidAgeError, UnexpectedFailureError
from voting_check_api.schemas.age_eligibility import ErrorCode


class TestB02ErrorCatalog:
    def test_blank_age_error(self) -> None:
        error = BlankAgeError()
        assert (error.code, error.status_code, error.message, error.field) == (
            ErrorCode.BLANK_AGE,
            400,
            "Please enter your age.",
            "enteredAge",
        )

    def test_not_valid_age_error(self) -> None:
        error = NotValidAgeError()
        assert (error.code, error.status_code, error.message, error.field) == (
            ErrorCode.NOT_VALID_AGE,
            400,
            "Please enter a valid age between 1 and 120.",
            "enteredAge",
        )


class TestB04ErrorCatalog:
    def test_unexpected_failure_error(self) -> None:
        error = UnexpectedFailureError()
        assert (error.code, error.status_code, error.message, error.field) == (
            ErrorCode.UNEXPECTED_FAILURE,
            500,
            "We couldn't check your eligibility right now. Please try again.",
            None,
        )
