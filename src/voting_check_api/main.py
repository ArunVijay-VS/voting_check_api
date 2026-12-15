"""Entry point: builds the app and starts the server. Wiring only."""

import uvicorn
from fastapi import FastAPI

from voting_check_api.api.error_handler import register_error_handlers
from voting_check_api.api.routes import age_eligibility_checks
from voting_check_api.config import Settings


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(title="Age Eligibility Check API", version="1.0.0")
    app.include_router(age_eligibility_checks.router, prefix=settings.base_path)
    register_error_handlers(app)
    return app


def run() -> None:
    settings = Settings()
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port)
