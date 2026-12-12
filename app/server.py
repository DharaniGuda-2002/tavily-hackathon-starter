"""Backend for The First 5 Minutes.

Run from the repo root:
    uv run uvicorn app.server:app --port 8000
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Literal

from dotenv import find_dotenv, load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

load_dotenv(find_dotenv())

from app import agent  # noqa: E402  (after load_dotenv, so the keys are in the environment)

Message = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class DangerRequest(BaseModel):
    message: Message


class AskRequest(BaseModel):
    message: Message
    county: Literal["Durham", "Wake", "Orange"]


app = FastAPI(title="The First 5 Minutes")

# Plain `def` routes run in a thread pool, so a slow /ask never blocks /danger.


@app.post("/danger")
def danger(body: DangerRequest) -> dict:
    return {"call_911": bool(agent.safety.check_danger(body.message))}


@app.post("/ask")
def ask(body: AskRequest) -> dict:
    return agent.answer(body.message, body.county)


# Mounted last, so it never shadows the API routes. Skipped until person 1 adds the folder.
STATIC = Path(__file__).parent / "static"
if STATIC.is_dir():
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
