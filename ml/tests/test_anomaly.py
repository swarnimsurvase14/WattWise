import pytest

from app.data import generate_synthetic_history, inject_anomaly
from app.models.anomaly import detect_anomalies


def _assert_valid_shape(result, n):
    assert len(result["anomalies"]) == n
    for a in result["anomalies"]:
        assert set(a) == {"month", "units", "is_anomaly", "severity", "reason"}
        assert 0 <= a["severity"] <= 1


def test_clean_seasonal_data_has_a_low_false_positive_rate():
    hist = generate_synthetic_history(years=3)
    result = detect_anomalies(hist)
    assert result["model_used"] == "isolation-forest"
    _assert_valid_shape(result, len(hist))
    flagged = sum(a["is_anomaly"] for a in result["anomalies"])
    # contamination is tuned to ~8%; allow some slack either way
    assert flagged <= len(hist) * 0.2


def test_injected_spike_is_flagged_with_high_severity():
    hist = generate_synthetic_history(years=3)
    spike_index = 20
    spiked = inject_anomaly(hist, spike_index, multiplier=2.2)
    result = detect_anomalies(spiked)

    spike_point = result["anomalies"][spike_index]
    assert spike_point["is_anomaly"] is True
    # it should be the single most severe point in the whole series
    assert spike_point["severity"] == max(a["severity"] for a in result["anomalies"])


def test_short_history_uses_mad_fallback():
    hist = generate_synthetic_history(years=1)[:6]
    spiked = inject_anomaly(hist, 3, multiplier=2.2)
    result = detect_anomalies(spiked)
    assert result["model_used"] == "mad-zscore"
    _assert_valid_shape(result, 6)
    assert result["anomalies"][3]["is_anomaly"] is True


def test_requires_minimum_history():
    from pydantic import ValidationError

    from app.schemas import AnomalyRequest

    with pytest.raises(ValidationError):
        AnomalyRequest(history=[{"month": "Jan", "units": 1}, {"month": "Feb", "units": 2}])


def test_flat_history_has_no_anomalies():
    flat = [{"month": m, "units": 250.0} for m in
            ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]]
    result = detect_anomalies(flat)
    assert all(not a["is_anomaly"] for a in result["anomalies"])
