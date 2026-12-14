"""Entry point: builds the app and starts the server. Wiring only."""

import uvicorn
from fastapi import FastAPI


def create_app() -> FastAPI:
    return FastAPI(title="Age Eligibility Check API", version="1.0.0")


app = create_app()


def run() -> None:
    uvicorn.run("voting_check_api.main:app")
