import pytest
from fastapi.testclient import TestClient

from voting_check_api.api.routes import age_eligibility_checks

PATH = "/age-eligibility/v1/age-eligibility-checks"


def _fail(_age: int) -> None:
    raise RuntimeError("forced failure inside the check")


class TestB04ErrorHandler:
    def test_unexpected_failure_returns_aec_5000(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(age_eligibility_checks, "decide_eligibility", _fail)
        sent = "3f2b6c1e-9a4d-4e2b-8c71-1d2e3f4a5b6c"
        response = client.post(PATH, json={"enteredAge": "25"}, headers={"X-Correlation-ID": sent})
        assert response.status_code == 500
        body = response.json()
        assert set(body) == {"error"}
        assert set(body["error"]) == {"code", "message", "correlationId", "timestamp"}
        assert body["error"]["code"] == "AEC-5000"
        assert body["error"]["message"] == (
            "We couldn't check your eligibility right now. Please try again."
        )
        assert body["error"]["correlationId"] == sent
        assert response.headers["X-Correlation-ID"] == sent
