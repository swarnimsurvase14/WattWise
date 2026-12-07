"""Model-selection orchestrator for forecasting.

Picks the best model the available history can safely support, and always
falls back a tier rather than letting a request fail:

  >= 24 months (2+ full years) -> Holt-Winters (captures real seasonality)
  >= 12 months (1+ full year)  -> XGBoost (lag + calendar features)
  <  12 months                  -> seasonal-naive baseline

If a higher-tier model raises for any reason (e.g. statsmodels failing to
converge on an unusual series), we catch it and drop down a tier rather
than surfacing a 500 to the frontend — a worse forecast beats no forecast.
"""

from __future__ import annotations

import logging
from typing import List

from .models.baseline import forecast_baseline
from .models.ml_model import MIN_POINTS as ML_MIN_POINTS
from .models.ml_model import forecast_ml
from .models.statistical import MIN_POINTS as STAT_MIN_POINTS
from .models.statistical import forecast_statistical

log = logging.getLogger("wattwise.ml.forecasting")


def forecast(history: List[dict], horizon: int = 3) -> dict:
    n = len(history)

    if n >= STAT_MIN_POINTS:
        try:
            result = forecast_statistical(history, horizon)
            result["notes"] = (
                f"Holt-Winters seasonal model, fit on {n} months of history."
            )
            return result
        except Exception as exc:  # pragma: no cover - defensive fallback
            log.warning("holt-winters failed (%s), falling back to xgboost", exc)

    if n >= ML_MIN_POINTS:
        try:
            result = forecast_ml(history, horizon)
            note = f"XGBoost lag-feature model, fit on {n} months of history."
            if n < STAT_MIN_POINTS:
                note += (
                    f" Seasonal model needs {STAT_MIN_POINTS}+ months "
                    f"({STAT_MIN_POINTS - n} more to go)."
                )
            result["notes"] = note
            return result
        except Exception as exc:  # pragma: no cover - defensive fallback
            log.warning("xgboost failed (%s), falling back to baseline", exc)

    result = forecast_baseline(history, horizon)
    result["notes"] = (
        f"Seasonal-naive baseline (only {n} months of history; "
        f"{ML_MIN_POINTS - n if n < ML_MIN_POINTS else 0} more needed for the ML model)."
    )
    return result
