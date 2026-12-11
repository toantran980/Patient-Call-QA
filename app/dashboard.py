from __future__ import annotations

import argparse
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .data_store import CallDataStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
store = CallDataStore(DATA_DIR)

app = FastAPI(title="Patient Call QA Dashboard", version="1.0")


@app.get("/api/health")
def health() -> dict:
    calls = store.calls()
    return {
        "status": "ok",
        "call_count": len(calls),
        "ogg_count": sum("conversation.ogg" in item["audio_files"] for item in calls),
        "mp3_count": sum("conversation.mp3" in item["audio_files"] for item in calls),
    }


@app.get("/api/calls")
def calls() -> list[dict]:
    return store.calls()


@app.get("/api/calls/{call_id}/transcript")
def transcript(call_id: str) -> dict:
    call_dir = store.calls_dir / call_id
    try:
        call_dir.resolve().relative_to(store.calls_dir.resolve())
    except ValueError:
        raise HTTPException(status_code=404, detail="Call not found")
    if not call_dir.is_dir():
        raise HTTPException(status_code=404, detail="Call not found")
    return {"call_id": call_id, "text": store.transcript(call_id)}


@app.get("/api/reports")
def reports() -> list[dict]:
    return store.reports()


@app.get("/api/reports/latest")
def latest_report() -> dict:
    return store.report()


@app.get("/api/reports/{filename}")
def report(filename: str) -> dict:
    if not filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="JSON report filename required")
    payload = store.report(filename)
    if not payload:
        raise HTTPException(status_code=404, detail="Report not found")
    return payload


@app.get("/api/scenarios")
def scenarios() -> list[dict]:
    return store.scenarios()


if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR), name="assets")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    page = FRONTEND_DIR / "index.html"
    if not page.exists():
        raise HTTPException(status_code=404, detail="Dashboard is not built")
    return FileResponse(page)


def cli() -> None:
    parser = argparse.ArgumentParser(description="Run the local call QA dashboard")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port)
