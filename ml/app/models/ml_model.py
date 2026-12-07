"""XGBoost forecaster: lag + calendar features, recursive multi-step forecast,
quantile regression for the low/high band.

Needs at least ``MIN_POINTS`` months so there are enough lag-feature rows
to fit on. With a household's real history this will be thin for a long
time (a year or two of bills), so this is deliberately a small, regularized
model rather than a deep one, and ``forecasting.py`` never trusts it alone
until there's enough data — see the model-selection notes there.
"""

from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from ..data import month_of_year, next_month_labels

MIN_POINTS = 12
LAGS = (1, 2, 3)

_XGB_PARAMS = dict(
    n_estimators=150,
    max_depth=2,
    learning_rate=0.08,
    subsample=0.9,
    colsample_bytree=0.9,
    reg_lambda=1.5,
    min_child_weight=2,
)


def _build_features(units: np.ndarray, moy: np.ndarray) -> pd.DataFrame:
    n = len(units)
    df = pd.DataFrame({"units": units, "moy": moy, "t": np.arange(n)})
    for lag in LAGS:
        df[f"lag_{lag}"] = df["units"].shift(lag)
    df["moy_sin"] = np.sin(2 * np.pi * df["moy"] / 12)
    df["moy_cos"] = np.cos(2 * np.pi * df["moy"] / 12)
    return df


_FEATURE_COLS = ["t", "moy_sin", "moy_cos"] + [f"lag_{l}" for l in LAGS]


def _fit_quantile(df: pd.DataFrame, alpha: float) -> XGBRegressor:
    model = XGBRegressor(
        objective="reg:quantileerror",
        quantile_alpha=alpha,
        **_XGB_PARAMS,
    )
    model.fit(df[_FEATURE_COLS], df["units"])
    return model


def forecast_ml(history: List[dict], horizon: int = 3) -> dict:
    units = np.array([p["units"] for p in history], dtype=float)
    n = len(units)
    if n < MIN_POINTS:
        raise ValueError(f"XGBoost model needs >= {MIN_POINTS} months, got {n}")

    moy = month_of_year(history)
    df = _build_features(units, moy).dropna().reset_index(drop=True)
    if len(df) < 4:
        raise ValueError("not enough rows left after building lag features")

    models = {q: _fit_quantile(df, q) for q in (0.1, 0.5, 0.9)}

    # Recursive forecasting: feed each prediction back in as the next lag.
    history_units = list(units)
    history_moy = list(moy)
    t_cursor = n
    preds = []
    for _ in range(horizon):
        next_moy = (history_moy[-1] + 1) % 12
        row = {
            "t": t_cursor,
            "moy_sin": np.sin(2 * np.pi * next_moy / 12),
            "moy_cos": np.cos(2 * np.pi * next_moy / 12),
        }
        for lag in LAGS:
            row[f"lag_{lag}"] = history_units[-lag]
        x = pd.DataFrame([row])[_FEATURE_COLS]

        mid = float(models[0.5].predict(x)[0])
        low = float(models[0.1].predict(x)[0])
        high = float(models[0.9].predict(x)[0])
        mid, low, high = (max(0.0, v) for v in (mid, low, high))
        if high < mid:
            high = mid
        if low > mid:
            low = mid

        preds.append((mid, low, high))
        history_units.append(mid)
        history_moy.append(next_moy)
        t_cursor += 1

    labels = next_month_labels(history, horizon)
    return {
        "forecast": [
            {
                "month": labels[i],
                "units": round(mid, 1),
                "low": round(low, 1),
                "high": round(high, 1),
            }
            for i, (mid, low, high) in enumerate(preds)
        ],
        "model_used": "xgboost",
    }
