from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

REAL_MOCK_HISTORY = [  # exactly frontend/src/data/mock.js's `history`
    {"month": "Jan", "units": 205}, {"month": "Feb", "units": 198},
    {"month": "Mar", "units": 242}, {"month": "Apr", "units": 331},
    {"month": "May", "units": 402}, {"month": "Jun", "units": 371},
    {"month": "Jul", "units": 318}, {"month": "Aug", "units": 305},
    {"month": "Sep", "units": 322}, {"month": "Oct", "units": 281},
    {"month": "Nov", "units": 236}, {"month": "Dec", "units": 214},
]


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_forecast_endpoint_with_real_frontend_mock_data():
    r = client.post("/forecast", json={"history": REAL_MOCK_HISTORY, "horizon": 3})
    assert r.status_code == 200
    body = r.json()
    assert len(body["forecast"]) == 3
    assert body["model_used"] == "xgboost"  # exactly 12 months -> ML tier
    for p in body["forecast"]:
        assert p["low"] <= p["units"] <= p["high"]


def test_anomaly_endpoint_with_real_frontend_mock_data():
    r = client.post("/anomaly", json={"history": REAL_MOCK_HISTORY})
    assert r.status_code == 200
    body = r.json()
    assert len(body["anomalies"]) == 12
    # Apr/May are the real spring AC ramp-up in the mock data - should
    # register as at least elevated, whether or not they cross the flag
    # threshold.
    by_month = {a["month"]: a for a in body["anomalies"]}
    assert by_month["Apr"]["severity"] > by_month["Jan"]["severity"]


def test_forecast_rejects_short_history_with_422():
    r = client.post("/forecast", json={"history": REAL_MOCK_HISTORY[:2]})
    assert r.status_code == 422


def test_forecast_rejects_bad_month_label():
    bad = [{"month": "Smarch", "units": 100}] * 3
    r = client.post("/forecast", json={"history": bad})
    assert r.status_code == 422
