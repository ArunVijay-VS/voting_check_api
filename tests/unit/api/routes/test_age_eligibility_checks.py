import pytest
from fastapi.testclient import TestClient

PATH = "/age-eligibility/v1/age-eligibility-checks"
ELIGIBLE_MESSAGE = "You are eligible to vote."
NOT_ELIGIBLE_MESSAGE = "You are not eligible to vote."
BLANK_MESSAGE = "Please enter your age."
NOT_VALID_MESSAGE = "Please enter a valid age between 1 and 120."


def _assert_refusal(response, code: str, message: str) -> None:
    assert response.status_code == 400
    body = response.json()
    assert set(body) == {"error"}
    error = body["error"]
    assert set(error) == {"code", "message", "field", "correlationId", "timestamp"}
    assert error["code"] == code
    assert error["message"] == message
    assert error["field"] == "enteredAge"
    assert error["correlationId"] == response.headers["X-Correlation-ID"]


class TestB03CheckHandler:
    # checkedAge is held back until readiness F-01 is settled (api-tasks.md B03, Blocked by),
    # so a success body carries the outcome and nothing else.
    @pytest.mark.parametrize(
        ("entered", "status", "message"),
        [
            ("18", "ELIGIBLE", ELIGIBLE_MESSAGE),
            ("17", "NOT_ELIGIBLE", NOT_ELIGIBLE_MESSAGE),
            ("1", "NOT_ELIGIBLE", NOT_ELIGIBLE_MESSAGE),
            ("120", "ELIGIBLE", ELIGIBLE_MESSAGE),
            (" 18 ", "ELIGIBLE", ELIGIBLE_MESSAGE),
            ("018", "ELIGIBLE", ELIGIBLE_MESSAGE),
        ],
    )
    def test_valid_age_returns_outcome(
        self, client: TestClient, entered: str, status: str, message: str
    ) -> None:
        response = client.post(PATH, json={"enteredAge": entered})
        assert response.status_code == 200
        assert response.json() == {"eligibilityStatus": status, "eligibilityMessage": message}

    @pytest.mark.parametrize(
        ("entered", "code", "message"),
        [
            ("", "AEC-4001", BLANK_MESSAGE),
            ("   ", "AEC-4001", BLANK_MESSAGE),
            ("0", "AEC-4002", NOT_VALID_MESSAGE),
            ("17.5", "AEC-4002", NOT_VALID_MESSAGE),
            ("+18", "AEC-4002", NOT_VALID_MESSAGE),
            ("121", "AEC-4002", NOT_VALID_MESSAGE),
            ("abc", "AEC-4002", NOT_VALID_MESSAGE),
        ],
    )
    def test_refused_age(self, client: TestClient, entered: str, code: str, message: str) -> None:
        _assert_refusal(client.post(PATH, json={"enteredAge": entered}), code, message)

    def test_no_body_is_blank(self, client: TestClient) -> None:
        _assert_refusal(client.post(PATH), "AEC-4001", BLANK_MESSAGE)

    def test_empty_object_is_blank(self, client: TestClient) -> None:
        _assert_refusal(client.post(PATH, json={}), "AEC-4001", BLANK_MESSAGE)

    def test_null_age_is_blank(self, client: TestClient) -> None:
        _assert_refusal(client.post(PATH, json={"enteredAge": None}), "AEC-4001", BLANK_MESSAGE)

    def test_not_valid_json_is_blank(self, client: TestClient) -> None:
        response = client.post(
            PATH, content=b"{not json", headers={"Content-Type": "application/json"}
        )
        _assert_refusal(response, "AEC-4001", BLANK_MESSAGE)

    def test_correlation_id_sent_is_returned(self, client: TestClient) -> None:
        sent = "3f2b6c1e-9a4d-4e2b-8c71-1d2e3f4a5b6c"
        for body in ({"enteredAge": "18"}, {"enteredAge": "abc"}):
            response = client.post(PATH, json=body, headers={"X-Correlation-ID": sent})
            assert response.headers["X-Correlation-ID"] == sent

    def test_correlation_id_created_when_missing(self, client: TestClient) -> None:
        for body in ({"enteredAge": "18"}, {"enteredAge": "abc"}):
            response = client.post(PATH, json=body)
            assert response.headers["X-Correlation-ID"]
