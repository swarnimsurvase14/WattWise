"""Holt-Winters (triple exponential smoothing) seasonal model.

The roadmap in the root README names "Prophet/XGBoost" for forecasting.
We use statsmodels' Holt-Winters here instead of Prophet: it needs no
compiled Stan backend (Prophet's install is heavy and flaky in sandboxed
environments), fits in milliseconds on a dozen points, and covers the same
job for a single monthly series — level + trend + yearly seasonality. If
the project later wants Prophet specifically (e.g. for holiday effects or
multiple seasonalities), this module is the one to swap.

Requires at least two full seasonal cycles (24 monthly points) to fit a
seasonal component safely; callers should route shorter histories to
``baseline`` instead (see ``forecasting.py``).
"""

from __future__ import annotations

from typing import List

import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from ..data import next_month_labels

MIN_POINTS = 24  # 2 full yearly cycles


def forecast_statistical(history: List[dict], horizon: int = 3) -> dict:
    units = np.array([p["units"] for p in history], dtype=float)
    n = len(units)
    if n < MIN_POINTS:
        raise ValueError(
            f"Holt-Winters needs >= {MIN_POINTS} months of history for seasonal "
            f"fitting, got {n}"
        )

    model = ExponentialSmoothing(
        units,
        trend="add",
        seasonal="add",
        seasonal_periods=12,
        initialization_method="estimated",
    ).fit(optimized=True)

    point_forecast = model.forecast(horizon)

    # Confidence band from the model's own in-sample residual spread,
    # widened with horizon (statsmodels' simulate() gives a sharper
    # interval but residual-based is robust and dependency-light).
    resid_std = float(np.std(model.resid)) if len(model.resid) else max(units.std(), 1.0)

    labels = next_month_labels(history, horizon)
    preds = []
    for i, v in enumerate(point_forecast):
        v = max(0.0, float(v))
        spread = resid_std * (1 + 0.25 * i)
        preds.append(
            {
                "month": labels[i],
                "units": round(v, 1),
                "low": round(max(0.0, v - spread), 1),
                "high": round(v + spread, 1),
            }
        )

    return {"forecast": preds, "model_used": "holt-winters"}
