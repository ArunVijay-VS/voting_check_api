from datetime import UTC, datetime

from voting_check_api.schemas.age_eligibility import (
    AgeEligibilityCheckRequest,
    AgeEligibilityCheckResponse,
    EligibilityStatus,
    ErrorCode,
    ErrorDetail,
    ErrorResponse,
)

CORRELATION_ID = "3f2b6c1e-9a4d-4e2b-8c71-1d2e3f4a5b6c"
TIMESTAMP = datetime(2026, 12, 14, 10, 15, 30, tzinfo=UTC)


class TestB01ContractTypes:
    def test_request_reads_entered_age_as_text(self) -> None:
        request = AgeEligibilityCheckRequest.model_validate({"enteredAge": "18"})
        assert request.entered_age == "18"
        assert request.model_dump(by_alias=True) == {"enteredAge": "18"}

    def test_request_entered_age_is_nullable(self) -> None:
        request = AgeEligibilityCheckRequest.model_validate({"enteredAge": None})
        assert request.entered_age is None

    def test_eligible_response_serialises_to_contract(self) -> None:
        response = AgeEligibilityCheckResponse(
            checked_age=18,
            eligibility_status=EligibilityStatus.ELIGIBLE,
            eligibility_message="You are eligible to vote.",
        )
        assert response.model_dump(mode="json", by_alias=True) == {
            "checkedAge": 18,
            "eligibilityStatus": "ELIGIBLE",
            "eligibilityMessage": "You are eligible to vote.",
        }

    def test_not_eligible_response_serialises_to_contract(self) -> None:
        response = AgeEligibilityCheckResponse(
            checked_age=17,
            eligibility_status=EligibilityStatus.NOT_ELIGIBLE,
            eligibility_message="You are not eligible to vote.",
        )
        assert response.model_dump(mode="json", by_alias=True) == {
            "checkedAge": 17,
            "eligibilityStatus": "NOT_ELIGIBLE",
            "eligibilityMessage": "You are not eligible to vote.",
        }

    def test_enum_values_match_contract(self) -> None:
        assert [s.value for s in EligibilityStatus] == ["ELIGIBLE", "NOT_ELIGIBLE"]
        assert [c.value for c in ErrorCode] == ["AEC-4001", "AEC-4002", "AEC-5000"]

    def test_validation_error_serialises_with_field(self) -> None:
        response = ErrorResponse(
            error=ErrorDetail(
                code=ErrorCode.NOT_VALID_AGE,
                message="Please enter a valid age between 1 and 120.",
                field="enteredAge",
                correlation_id=CORRELATION_ID,
                timestamp=TIMESTAMP,
            )
        )
        assert response.model_dump(mode="json", by_alias=True, exclude_none=True) == {
            "error": {
                "code": "AEC-4002",
                "message": "Please enter a valid age between 1 and 120.",
                "field": "enteredAge",
                "correlationId": CORRELATION_ID,
                "timestamp": "2026-12-14T10:15:30Z",
            }
        }

    def test_server_error_serialises_without_field(self) -> None:
        response = ErrorResponse(
            error=ErrorDetail(
                code=ErrorCode.UNEXPECTED_FAILURE,
                message="We couldn't check your eligibility right now. Please try again.",
                correlation_id=CORRELATION_ID,
                timestamp=TIMESTAMP,
            )
        )
        body = response.model_dump(mode="json", by_alias=True, exclude_none=True)
        assert body == {
            "error": {
                "code": "AEC-5000",
                "message": "We couldn't check your eligibility right now. Please try again.",
                "correlationId": CORRELATION_ID,
                "timestamp": "2026-12-14T10:15:30Z",
            }
        }
        assert "field" not in body["error"]
