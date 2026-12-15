"""Settings for the whole service, read from the environment through named fields."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Every field is optional; the defaults are the local run the design names (DD-03)."""

    model_config = SettingsConfigDict(env_prefix="VOTING_CHECK_API_", env_file=".env")

    host: str = "localhost"
    port: int = 8080
    base_path: str = "/age-eligibility/v1"
    service_name: str = "age-eligibility-service"
    environment: str = "local"
