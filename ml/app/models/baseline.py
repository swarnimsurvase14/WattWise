"""Guaranteed-to-work fallback model.

This is a direct upgrade of the frontend's current placeholder
(``frontend/src/lib/energy.js:forecast``) — same idea (recent average +
trend), but seasonally aware: it adjusts by how last year's same month
compared to last year's average, when a prior cycle is available. With
fewer than 12 points it degrades to the original trend-only behaviour.

Used whenever there isn't enough history for the statistical or ML model
to fit safely, and as the last-resort fallback if either of those raises.
"""

from __future__ import annotations

from typing import List

import numpy as np

from ..data import next_month_labels


def forecast_baseline(history: List[dict], horizon: int = 3) -> dict:
    units = np.array([p["units"] for p in history], dtype=float)
    n = len(units)

    recent = units[-3:] if n >= 3 else units
    avg = recent.mean()
    slope = (recent[-1] - recent[0]) / max(1, len(recent) - 1)

    # Seasonal nudge: if we have a full prior year, scale by how that
    # calendar month typically sits relative to the yearly average.
    seasonal_factor = np.ones(horizon)
    if n >= 12:
        prior_year = units[-12:]
        prior_avg = prior_year.mean() or 1.0
        for i in range(horizon):
            same_month_last_year = prior_year[(n - 12 + i) % 12] if n >= 12 else prior_avg
            seasonal_factor[i] = same_month_last_year / prior_avg

    preds = []
    for i in range(horizon):
        trend_component = avg + slope * (i + 1) * 0.6
        v = max(0.0, trend_component * seasonal_factor[i])
        spread = max(v * 0.08, 8.0) * (1 + 0.15 * i)  # widen with horizon
        preds.append((v, spread))

    labels = next_month_labels(history, horizon)
    return {
        "forecast": [
            {
                "month": labels[i],
                "units": round(v, 1),
                "low": round(max(0.0, v - s), 1),
                "high": round(v + s, 1),
            }
            for i, (v, s) in enumerate(preds)
        ],
        "model_used": "baseline-seasonal-naive",
    }
