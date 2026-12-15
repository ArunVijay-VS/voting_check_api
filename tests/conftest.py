import pytest
from fastapi.testclient import TestClient

from voting_check_api.config import Settings
from voting_check_api.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(host="localhost", port=8080, base_path="/age-eligibility/v1")


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings), raise_server_exceptions=False)
