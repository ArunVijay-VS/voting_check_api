import pytest

from voting_check_api.errors import BlankAgeError, NotValidAgeError
from voting_check_api.schemas.age_eligibility import ErrorCode
from voting_check_api.services.age_validation import validate_entered_age


class TestB02AgeValidation:
    @pytest.mark.parametrize(("entered", "expected"), [("1", 1), ("120", 120)])
    def test_boundaries_are_valid(self, entered: str, expected: int) -> None:
        assert validate_entered_age(entered) == expected

    @pytest.mark.parametrize("entered", ["0", "121"])
    def test_outside_boundaries_is_not_valid(self, entered: str) -> None:
        with pytest.raises(NotValidAgeError) as raised:
            validate_entered_age(entered)
        assert raised.value.code == ErrorCode.NOT_VALID_AGE

    @pytest.mark.parametrize("entered", ["   ", "", None])
    def test_blank_is_refused(self, entered: str | None) -> None:
        with pytest.raises(BlankAgeError) as raised:
            validate_entered_age(entered)
        assert raised.value.code == ErrorCode.BLANK_AGE

    @pytest.mark.parametrize(("entered", "expected"), [(" 18 ", 18), ("018", 18), ("0018", 18)])
    def test_spaces_and_leading_zeros_are_ignored(self, entered: str, expected: int) -> None:
        assert validate_entered_age(entered) == expected

    @pytest.mark.parametrize("entered", ["-5", "+18", "17.5", "18.0", "abc"])
    def test_not_a_whole_number_is_not_valid(self, entered: str) -> None:
        with pytest.raises(NotValidAgeError) as raised:
            validate_entered_age(entered)
        assert raised.value.code == ErrorCode.NOT_VALID_AGE
