import io
import json

import pytest
from fastapi.testclient import TestClient

from voting_check_api.api.routes import age_eligibility_checks
from voting_check_api.config import Settings
from voting_check_api.logging_setup import configure_logging

PATH = "/age-eligibility/v1/age-eligibility-checks"
CORRELATION_ID = "3f2b6c1e-9a4d-4e2b-8c71-1d2e3f4a5b6c"
MANDATORY = {
    "timestamp",
    "level",
    "correlationId",
    "service",
    "environment",
    "endpoint",
    "statusCode",
    "durationMs",
    "message",
}


@pytest.fixture
def log_stream(client: TestClient, settings: Settings) -> io.StringIO:
    stream = io.StringIO()
    configure_logging(settings, stream)
    return stream


def _entries(stream: io.StringIO) -> list[dict]:
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def _post(client: TestClient, entered: str) -> None:
    client.post(PATH, json={"enteredAge": entered}, headers={"X-Correlation-ID": CORRELATION_ID})


def _assert_common(entries: list[dict]) -> None:
    for entry in entries:
        assert MANDATORY <= set(entry)
        assert entry["correlationId"] == CORRELATION_ID
        assert entry["service"] == "age-eligibility-service"
        assert entry["environment"] == "local"
        assert entry["endpoint"] == f"POST {PATH}"
        assert entry["timestamp"].endswith("Z")


class TestB05LogPoints:
    def test_successful_request(self, client: TestClient, log_stream: io.StringIO) -> None:
        _post(client, "18")
        entries = _entries(log_stream)
        assert [(e["level"], e["message"]) for e in entries] == [
            ("INFO", "Request in"),
            ("INFO", "Eligibility decided"),
            ("INFO", "Response out"),
        ]
        _assert_common(entries)
        assert entries[1]["eligibilityStatus"] == "ELIGIBLE"
        assert entries[2]["statusCode"] == 200
        assert isinstance(entries[2]["durationMs"], int | float)

    @pytest.mark.parametrize(("entered", "code"), [("   ", "AEC-4001"), ("abc", "AEC-4002")])
    def test_refused_request(
        self, client: TestClient, log_stream: io.StringIO, entered: str, code: str
    ) -> None:
        _post(client, entered)
        entries = _entries(log_stream)
        assert [(e["level"], e["message"]) for e in entries] == [
            ("INFO", "Request in"),
            ("WARN", "Request validation refused"),
            ("INFO", "Response out"),
        ]
        _assert_common(entries)
        assert entries[1]["errorCode"] == code
        assert entries[1]["field"] == "enteredAge"
        assert entries[2]["statusCode"] == 400

    def test_unexpected_failure(
        self, client: TestClient, log_stream: io.StringIO, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def fail(_age: int) -> None:
            raise RuntimeError("forced failure inside the check")

        monkeypatch.setattr(age_eligibility_checks, "decide_eligibility", fail)
        _post(client, "25")
        entries = _entries(log_stream)
        assert [(e["level"], e["message"]) for e in entries] == [
            ("INFO", "Request in"),
            ("ERROR", "Check failed unexpectedly"),
            ("INFO", "Response out"),
        ]
        _assert_common(entries)
        assert entries[1]["errorCode"] == "AEC-5000"
        assert entries[1]["exceptionType"] == "RuntimeError"
        assert "Traceback" in entries[1]["stackTrace"]
        assert entries[2]["statusCode"] == 500

    @pytest.mark.parametrize("entered", ["37", "137"])
    def test_age_and_bodies_never_logged(
        self, client: TestClient, log_stream: io.StringIO, entered: str
    ) -> None:
        _post(client, entered)
        entries = _entries(log_stream)
        assert entries
        for entry in entries:
            assert not {"enteredAge", "checkedAge", "body", "requestBody", "responseBody"} & set(
                entry
            )
            for value in entry.values():
                assert value not in (entered, int(entered))
                assert not (isinstance(value, str) and "eligibilityMessage" in value)
