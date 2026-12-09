"""WattWise ML service.

Standalone FastAPI app for forecasting and anomaly detection, per
docs/ARCHITECTURE.md's planned ML layer ("React PWA -> FastAPI ->
PostgreSQL -> ML service (forecast, anomaly) + LLM agent").

Run directly for local dev:
    uvicorn app.main:app --reload --port 8001

In production this is meant to sit behind the FastAPI backend (backend/),
which proxies GET /api/forecast to this service's POST /forecast once the
backend exists, rather than the frontend calling it directly.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .forecasting import forecast as run_forecast
from .models.anomaly import detect_anomalies
from .schemas import (
    AnomalyRequest,
    AnomalyResponse,
    ForecastRequest,
    ForecastResponse,
)

app = FastAPI(
    title="WattWise ML Service",
    description="Bill forecasting and usage-anomaly detection for WattWise.",
    version="0.1.0",
)

# Local dev only — the deployed service should sit behind the backend,
# not take cross-origin calls from arbitrary frontends.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/forecast", response_model=ForecastResponse)
def forecast(req: ForecastRequest) -> ForecastResponse:
    history = [p.model_dump() for p in req.history]
    try:
        result = run_forecast(history, req.horizon)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"forecast failed: {exc}") from exc
    return ForecastResponse(**result)


@app.post("/anomaly", response_model=AnomalyResponse)
def anomaly(req: AnomalyRequest) -> AnomalyResponse:
    history = [p.model_dump() for p in req.history]
    try:
        result = detect_anomalies(history)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"anomaly detection failed: {exc}") from exc
    return AnomalyResponse(**result)
