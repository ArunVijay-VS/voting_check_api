"""Entry point: builds the app and starts the server. Wiring only."""

import uvicorn
from fastapi import FastAPI

from voting_check_api.api.error_handler import register_error_handlers
from voting_check_api.api.routes import age_eligibility_checks
from voting_check_api.config import Settings
from voting_check_api.logging_setup import configure_logging, log_request


def create_app(settings: Settings) -> FastAPI:
    configure_logging(settings)
    app = FastAPI(title="Age Eligibility Check API", version="1.0.0")
    app.middleware("http")(log_request)
    app.include_router(age_eligibility_checks.router, prefix=settings.base_path)
    register_error_handlers(app)
    return app


def run() -> None:
    settings = Settings()
    # Uvicorn's own access log is off: only the design's log points are written.
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, access_log=False)
