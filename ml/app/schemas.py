"""Pydantic I/O schemas for the WattWise ML service.

These mirror the shape the frontend already uses (see
``frontend/src/data/mock.js`` and ``frontend/src/lib/energy.js``):
history points are ``{ month, units }`` and a forecast point is
``{ month, units, low, high }``. Keeping the wire format identical means
``frontend/src/api/client.js`` can eventually call this service (directly,
or proxied through the FastAPI backend in ``backend/``) with no reshaping.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

MONTH_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
_MONTH_SET = set(MONTH_ORDER)


class HistoryPoint(BaseModel):
    """One billed month of usage.

    ``month`` accepts either a bare 3-letter label ("Jan") as the mock data
    does today, or a "Jan 2026" style label once the backend starts
    stamping real years. Only the label text is required; order in the
    submitted list is what defines chronology.
    """

    month: str
    units: float = Field(ge=0)

    @field_validator("month")
    @classmethod
    def _check_month(cls, v: str) -> str:
        token = v.strip().split()[0][:3].title()
        if token not in _MONTH_SET:
            raise ValueError(f"unrecognized month label: {v!r}")
        return v


class ForecastRequest(BaseModel):
    history: List[HistoryPoint]
    horizon: int = Field(default=3, ge=1, le=12)

    @field_validator("history")
    @classmethod
    def _min_history(cls, v: List[HistoryPoint]) -> List[HistoryPoint]:
        if len(v) < 3:
            raise ValueError("need at least 3 months of history to forecast")
        return v


class ForecastPoint(BaseModel):
    month: str
    units: float
    low: float
    high: float


class ForecastResponse(BaseModel):
    forecast: List[ForecastPoint]
    model_used: str
    notes: Optional[str] = None


class AnomalyRequest(BaseModel):
    history: List[HistoryPoint]

    @field_validator("history")
    @classmethod
    def _min_history(cls, v: List[HistoryPoint]) -> List[HistoryPoint]:
        if len(v) < 4:
            raise ValueError("need at least 4 months of history to flag anomalies")
        return v


class AnomalyPoint(BaseModel):
    month: str
    units: float
    is_anomaly: bool
    severity: float = Field(description="0-1 score, higher = more anomalous")
    reason: str


class AnomalyResponse(BaseModel):
    anomalies: List[AnomalyPoint]
    model_used: str
