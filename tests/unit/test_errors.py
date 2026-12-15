from voting_check_api.errors import BlankAgeError, NotValidAgeError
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
