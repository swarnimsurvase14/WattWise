import numpy as np
import pytest

from app.data import generate_synthetic_history
from app.forecasting import forecast
from app.models.baseline import forecast_baseline
from app.models.ml_model import forecast_ml
from app.models.statistical import forecast_statistical


def _assert_valid_shape(result, horizon):
    assert len(result["forecast"]) == horizon
    for point in result["forecast"]:
        assert set(point) == {"month", "units", "low", "high"}
        assert point["low"] <= point["units"] <= point["high"]
        assert point["units"] >= 0


@pytest.mark.parametrize(
    "years,expected_model",
    [(1, "xgboost"), (2, "holt-winters"), (3, "holt-winters")],
)
def test_model_selection_by_history_length(years, expected_model):
    hist = generate_synthetic_history(years=years)
    result = forecast(hist, horizon=3)
    assert result["model_used"] == expected_model
    _assert_valid_shape(result, 3)


def test_short_history_uses_baseline():
    hist = generate_synthetic_history(years=1)[:6]
    result = forecast(hist, horizon=2)
    assert result["model_used"] == "baseline-seasonal-naive"
    _assert_valid_shape(result, 2)


def test_baseline_never_raises_on_minimum_history():
    hist = generate_synthetic_history(years=1)[:3]
    result = forecast_baseline(hist, horizon=3)
    _assert_valid_shape(result, 3)


def test_horizon_is_respected():
    hist = generate_synthetic_history(years=3)
    for h in (1, 3, 6, 12):
        result = forecast(hist, horizon=h)
        assert len(result["forecast"]) == h


def test_statistical_model_requires_two_years():
    with pytest.raises(ValueError):
        forecast_statistical(generate_synthetic_history(years=1), horizon=3)


def test_ml_model_requires_full_year():
    with pytest.raises(ValueError):
        forecast_ml(generate_synthetic_history(years=1)[:6], horizon=3)


def _mape(actual, predicted):
    actual, predicted = np.array(actual), np.array(predicted)
    return float(np.mean(np.abs((actual - predicted) / actual)) * 100)


def test_holtwinters_beats_naive_average_on_seasonal_data():
    """Backtest: train on the first 3 years, predict the held-out 4th
    year, and check the seasonal model tracks actual seasonality better
    than a flat trailing-average guess would."""
    full = generate_synthetic_history(years=4, seed=42)
    train, held_out = full[:36], full[36:]

    result = forecast_statistical(train, horizon=12)
    predicted = [p["units"] for p in result["forecast"]]
    actual = [p["units"] for p in held_out]

    naive_guess = [np.mean([p["units"] for p in train[-3:]])] * 12

    model_mape = _mape(actual, predicted)
    naive_mape = _mape(actual, naive_guess)

    assert model_mape < naive_mape, (
        f"Holt-Winters MAPE {model_mape:.1f}% should beat flat-average "
        f"MAPE {naive_mape:.1f}% on clearly seasonal data"
    )


def test_forecast_rejects_too_little_history():
    from pydantic import ValidationError

    from app.schemas import ForecastRequest

    with pytest.raises(ValidationError):
        ForecastRequest(history=[{"month": "Jan", "units": 100}, {"month": "Feb", "units": 90}])
