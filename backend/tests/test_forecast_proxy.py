"""Tests the proxy logic in isolation from the real ml/ service: httpx.post
is monkeypatched so these don't require the ml service to be running."""

import httpx
import pytest

from app.routers import forecast as forecast_router


class _FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload
        self.text = str(payload)

    def json(self):
        return self._payload


def test_forecast_proxies_to_ml_service(client, monkeypatch):
    captured = {}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["json"] = json
        return _FakeResponse(200, {
            "forecast": [{"month": "Jan", "units": 300, "low": 280, "high": 320}],
            "model_used": "xgboost",
            "notes": "fake",
        })

    monkeypatch.setattr(forecast_router.httpx, "post", fake_post)

    r = client.get("/api/forecast?horizon=1")
    assert r.status_code == 200
    assert r.json()["model_used"] == "xgboost"
    assert captured["url"].endswith("/forecast")
    assert len(captured["json"]["history"]) == 12
    assert captured["json"]["horizon"] == 1


def test_anomalies_proxies_to_ml_service(client, monkeypatch):
    def fake_post(url, json, timeout):
        return _FakeResponse(200, {"anomalies": [], "model_used": "isolation-forest"})

    monkeypatch.setattr(forecast_router.httpx, "post", fake_post)
    r = client.get("/api/usage/anomalies")
    assert r.status_code == 200
    assert r.json()["model_used"] == "isolation-forest"


def test_forecast_returns_503_when_ml_service_unreachable(client, monkeypatch):
    def fake_post(url, json, timeout):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(forecast_router.httpx, "post", fake_post)
    r = client.get("/api/forecast")
    assert r.status_code == 503
    assert "unreachable" in r.json()["detail"]


def test_forecast_propagates_ml_validation_error(client, monkeypatch):
    def fake_post(url, json, timeout):
        return _FakeResponse(422, {"detail": "bad input"})

    monkeypatch.setattr(forecast_router.httpx, "post", fake_post)
    r = client.get("/api/forecast")
    assert r.status_code == 422
    assert r.json()["detail"] == "bad input"


def test_forecast_horizon_out_of_range_rejected(client):
    r = client.get("/api/forecast?horizon=99")
    assert r.status_code == 422
