"""Anomaly detection over a household's monthly billed units.

Flags months that look unusual for *this* household — a spike worth
asking "did we leave the AC running?" about, or a drop worth double
-checking the meter reading on.

Two tiers, chosen by how much history is available:

- n >= 8: IsolationForest over [unit level, trend-deviation, month-over
  -month change]. Enough points for the forest to learn what "normal"
  spread looks like for this series.
- n <  8: a robust z-score (median absolute deviation) on raw units.
  IsolationForest is unreliable with only a handful of samples; MAD-based
  thresholds degrade more gracefully and are still a pattern a stats
  beginner's course of study would recognise.
"""

from __future__ import annotations

from typing import List

import numpy as np
from sklearn.ensemble import IsolationForest

from ..data import month_of_year

IFOREST_MIN_POINTS = 8
_MAD_THRESHOLD = 3.5  # modified z-score threshold, standard default


def _expected_values(units: np.ndarray, moy: np.ndarray, window: int = 3) -> np.ndarray:
    """Each point's "expected" value, used to measure how far it deviates.

    Plain trailing-average expectations misfire on seasonal data: every
    April->May jump from a winter-month average would look like a spike,
    when it's just summer arriving. So where a prior occurrence of the
    *same calendar month* exists, expect this month to look like that one
    (seasonal-naive); only fall back to a trailing window when there's no
    prior year to compare against yet.
    """
    expected = units.copy()
    for i in range(len(units)):
        same_month_prior = [units[j] for j in range(i) if moy[j] == moy[i]]
        if same_month_prior:
            expected[i] = np.mean(same_month_prior[-2:])  # last 1-2 occurrences
        elif i >= window:
            expected[i] = units[i - window:i].mean()
        # else: no prior same-month and not enough trailing history -> no
        # baseline to compare against, expected stays as the value itself
        # (deviation 0, can't yet be called anomalous).
    return expected


def _isolation_forest(history: List[dict]) -> dict:
    units = np.array([p["units"] for p in history], dtype=float)
    n = len(units)
    moy = month_of_year(history)

    expected = _expected_values(units, moy)
    deviation = units - expected
    # A z-scored residual, not raw units/deviation: raw magnitude just
    # encodes "which season is it" (summer months are legitimately bigger
    # numbers), which would otherwise bias the forest toward flagging
    # every high-consumption month regardless of whether it's expected.
    resid_std = deviation.std() or 1.0
    resid_z = deviation / resid_std
    pct_change = np.zeros(n)
    pct_change[1:] = np.divide(
        np.diff(units), units[:-1], out=np.zeros(n - 1), where=units[:-1] != 0
    )

    X = np.column_stack([resid_z, pct_change])
    clf = IsolationForest(
        n_estimators=200, contamination=0.08, random_state=7
    ).fit(X)
    raw_scores = clf.score_samples(X)  # higher = more normal
    # Map to 0..1 severity where 1 = most anomalous in this batch.
    lo, hi = raw_scores.min(), raw_scores.max()
    spread = (hi - lo) or 1.0
    severity = (hi - raw_scores) / spread
    is_outlier = clf.predict(X) == -1

    out = []
    for i, p in enumerate(history):
        reason = "within normal range for this household"
        if is_outlier[i]:
            direction = "above" if deviation[i] > 0 else "below"
            pct = abs(pct_change[i]) * 100
            reason = (
                f"{pct:.0f}% {direction} the recent trend "
                f"({'up' if deviation[i] > 0 else 'down'} {abs(deviation[i]):.0f} kWh "
                f"vs. the prior 3-month average)"
            )
        out.append(
            {
                "month": p["month"],
                "units": p["units"],
                "is_anomaly": bool(is_outlier[i]),
                "severity": round(float(severity[i]), 3),
                "reason": reason,
            }
        )
    return {"anomalies": out, "model_used": "isolation-forest"}


def _mad_fallback(history: List[dict]) -> dict:
    units = np.array([p["units"] for p in history], dtype=float)
    median = np.median(units)
    mad = np.median(np.abs(units - median)) or 1.0
    modified_z = 0.6745 * (units - median) / mad
    severity = np.clip(np.abs(modified_z) / (_MAD_THRESHOLD * 2), 0, 1)

    out = []
    for i, p in enumerate(history):
        flagged = abs(modified_z[i]) > _MAD_THRESHOLD
        direction = "above" if units[i] > median else "below"
        reason = (
            f"{abs(units[i] - median):.0f} kWh {direction} this household's "
            f"typical month (median {median:.0f} kWh)"
            if flagged
            else "within normal range for this household"
        )
        out.append(
            {
                "month": p["month"],
                "units": p["units"],
                "is_anomaly": bool(flagged),
                "severity": round(float(severity[i]), 3),
                "reason": reason,
            }
        )
    return {"anomalies": out, "model_used": "mad-zscore"}


def detect_anomalies(history: List[dict]) -> dict:
    if len(history) >= IFOREST_MIN_POINTS:
        return _isolation_forest(history)
    return _mad_fallback(history)
