"""Synthetic multi-year household-energy history, for backtesting.

The repo's real sample history (``frontend/src/data/mock.js``) is only 12
points — one calendar year, no repeats. That's enough to *render* a chart
but not enough to validate a seasonal model against: with a single cycle
there is no second occurrence of "July" to check a July prediction
against. Prophet/Holt-Winters-style seasonality needs >= 2 full cycles to
mean anything.

So for development and testing we generate longer synthetic histories that
look like a real Indian household's bill: a mild upward trend (more
appliances over time), a summer cooling bump (AC load, Apr-Jun), a smaller
winter bump (geyser load, Dec-Jan), and noise. This is only used by tests
and the evaluation script — at runtime the service forecasts whatever
history the caller actually sends, real or synthetic.
"""

from __future__ import annotations

from typing import List

import numpy as np

from .schemas import MONTH_ORDER

# Relative seasonal multiplier by calendar month (1.0 = average month).
# Rough shape for a Pune/Maharashtra household: summer AC peak Apr-Jun,
# smaller winter geyser/heater bump Nov-Jan, shoulder months lower.
_SEASONAL_SHAPE = {
    "Jan": 1.00, "Feb": 0.92, "Mar": 1.05, "Apr": 1.35, "May": 1.55,
    "Jun": 1.40, "Jul": 1.15, "Aug": 1.08, "Sep": 1.10, "Oct": 0.98,
    "Nov": 0.90, "Dec": 0.95,
}


def generate_synthetic_history(
    years: int = 3,
    base_units: float = 260.0,
    trend_per_year: float = 10.0,
    noise_std: float = 12.0,
    seed: int | None = 7,
) -> List[dict]:
    """Return ``years`` * 12 points of ``{month, units}``, oldest first.

    Deterministic by default (``seed=7``) so tests are reproducible; pass
    ``seed=None`` for a fresh random draw.
    """
    rng = np.random.default_rng(seed)
    points: List[dict] = []
    for y in range(years):
        trend = base_units + trend_per_year * y
        for m in MONTH_ORDER:
            seasonal = _SEASONAL_SHAPE[m]
            noise = rng.normal(0, noise_std)
            units = max(0.0, trend * seasonal + noise)
            points.append({"month": m, "units": round(units, 1)})
    return points


def inject_anomaly(history: List[dict], index: int, multiplier: float = 1.9) -> List[dict]:
    """Return a copy of ``history`` with one month spiked, for testing anomaly detection."""
    out = [dict(p) for p in history]
    out[index]["units"] = round(out[index]["units"] * multiplier, 1)
    return out


def month_index(history: List[dict]) -> np.ndarray:
    """A simple 0..n-1 time index — chronology is the list order, not the label."""
    return np.arange(len(history))


def month_of_year(history: List[dict]) -> np.ndarray:
    """Calendar-month feature (0-11) parsed from each point's label, for seasonality."""
    lookup = {m: i for i, m in enumerate(MONTH_ORDER)}
    out = np.zeros(len(history), dtype=int)
    for i, p in enumerate(history):
        token = p["month"].strip().split()[0][:3].title()
        out[i] = lookup.get(token, i % 12)
    return out


def next_month_labels(history: List[dict], horizon: int) -> List[str]:
    """Continue the month-name cycle for ``horizon`` steps past the last entry."""
    lookup = {m: i for i, m in enumerate(MONTH_ORDER)}
    last_token = history[-1]["month"].strip().split()[0][:3].title()
    last_idx = lookup.get(last_token, len(history) - 1 % 12)
    return [MONTH_ORDER[(last_idx + i + 1) % 12] for i in range(horizon)]
