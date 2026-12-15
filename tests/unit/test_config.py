from voting_check_api.config import Settings


class TestB03Settings:
    def test_defaults_are_the_local_run(self) -> None:
        settings = Settings(_env_file=None)
        assert (settings.host, settings.port, settings.base_path) == (
            "localhost",
            8080,
            "/age-eligibility/v1",
        )
