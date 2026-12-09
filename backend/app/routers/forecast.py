"""Proxies to the ml/ service (see ml/README.md) rather than reimplementing
forecasting/anomaly-detection here. Per docs/ARCHITECTURE.md's diagram
("React PWA -> FastAPI -> PostgreSQL -> ML service"), the backend is the
only thing the frontend talks to; this is where that hop happens.

ML_SERVICE_URL defaults to the ml/ service's own default port (see
ml/app/main.py's docstring: `uvicorn app.main:app --port 8001`).
"""

from __future__ import annotations

import os

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import MonthlyUsage

router = APIRouter(prefix="/api", tags=["forecast"])

ML_SERVICE_URL = os.environ.get("ML_SERVICE_URL", "http://localhost:8001")
_TIMEOUT = 10.0


def _history_payload(db: Session) -> list[dict]:
    rows = db.query(MonthlyUsage).order_by(MonthlyUsage.seq).all()
    return [{"month": r.month, "units": r.units} for r in rows]


def _call_ml(path: str, payload: dict) -> dict:
    try:
        resp = httpx.post(f"{ML_SERVICE_URL}{path}", json=payload, timeout=_TIMEOUT)
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                f"ML service unreachable at {ML_SERVICE_URL}{path} ({exc}). "
                f"Is it running? (cd ml && uvicorn app.main:app --port 8001)"
            ),
        ) from exc
    if resp.status_code >= 400:
        raise HTTPException(status_code=resp.status_code, detail=resp.json().get("detail", resp.text))
    return resp.json()


@router.get("/forecast")
def forecast(horizon: int = Query(default=3, ge=1, le=12), db: Session = Depends(get_db)):
    history = _history_payload(db)
    if len(history) < 3:
        raise HTTPException(status_code=422, detail="need at least 3 months of history to forecast")
    return _call_ml("/forecast", {"history": history, "horizon": horizon})


@router.get("/usage/anomalies")
def anomalies(db: Session = Depends(get_db)):
    history = _history_payload(db)
    if len(history) < 4:
        raise HTTPException(status_code=422, detail="need at least 4 months of history to flag anomalies")
    return _call_ml("/anomaly", {"history": history})
