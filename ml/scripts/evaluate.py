#!/usr/bin/env python3
"""Rolling-origin backtest: compare the three forecast models on synthetic
multi-year data, reporting MAPE (mean absolute percentage error).

This is the "Evaluation (forecast MAPE...)" item from the root README's
roadmap. Real evaluation will eventually use the household's actual bill
history once the backend persists it; until then this validates the
models against data with known, designed-in structure (trend + seasonality
+ noise) so we can sanity-check that each model is actually tracking that
structure and not just memorizing noise.

Usage:
    python scripts/evaluate.py
    python scripts/evaluate.py --years 5 --horizon 3 --folds 6
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from app.data import generate_synthetic_history
from app.models.baseline import forecast_baseline
from app.models.ml_model import forecast_ml
from app.models.statistical import forecast_statistical

MODELS = {
    "baseline-seasonal-naive": forecast_baseline,
    "xgboost": forecast_ml,
    "holt-winters": forecast_statistical,
}


def mape(actual, predicted) -> float:
    actual, predicted = np.array(actual, dtype=float), np.array(predicted, dtype=float)
    mask = actual != 0
    return float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100)


def rolling_origin_backtest(history, model_fn, horizon: int, folds: int, min_train: int):
    """Walk the origin forward `folds` times, each time training on
    everything before it and scoring the next `horizon` months."""
    errors = []
    n = len(history)
    first_origin = max(min_train, n - folds - horizon + 1)
    for origin in range(first_origin, n - horizon + 1):
        train = history[:origin]
        actual = [p["units"] for p in history[origin:origin + horizon]]
        try:
            result = model_fn(train, horizon)
        except ValueError:
            continue  # not enough history yet for this model at this origin
        predicted = [p["units"] for p in result["forecast"]]
        errors.append(mape(actual, predicted))
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", type=int, default=5, help="years of synthetic history to generate")
    ap.add_argument("--horizon", type=int, default=3, help="months ahead to forecast each fold")
    ap.add_argument("--folds", type=int, default=8, help="number of rolling-origin folds")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    history = generate_synthetic_history(years=args.years, seed=args.seed)
    print(f"Backtesting on {len(history)} months of synthetic data "
          f"({args.years} years), horizon={args.horizon}, folds={args.folds}\n")

    print(f"{'model':<24}{'folds scored':<14}{'mean MAPE %':<14}{'median MAPE %'}")
    for name, fn in MODELS.items():
        min_train = {"baseline-seasonal-naive": 3, "xgboost": 12, "holt-winters": 24}[name]
        errors = rolling_origin_backtest(history, fn, args.horizon, args.folds, min_train)
        if not errors:
            print(f"{name:<24}{'0':<14}{'n/a':<14}{'n/a'}")
            continue
        print(f"{name:<24}{len(errors):<14}{np.mean(errors):<14.2f}{np.median(errors):.2f}")

    print(
        "\nNote: lower MAPE is better. The baseline is expected to lose to "
        "xgboost/holt-winters here because the synthetic data has real "
        "trend+seasonality structure those models can learn and the naive "
        "baseline can't."
    )


if __name__ == "__main__":
    main()
