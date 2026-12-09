import pytest

from app.tariff import compute_bill


def test_bill_estimate_matches_seeded_appliances(client):
    r = client.get("/api/bill/estimate")
    assert r.status_code == 200
    body = r.json()
    assert body["units"] > 0
    assert body["total"] > body["energy_charge"]  # fixed charge + duty add on top
    # allow for the server rounding `units` before computing co2_kg from it
    assert body["co2_kg"] == pytest.approx(body["units"] * 0.82, abs=0.1)


def test_history_is_seeded_and_ordered(client):
    r = client.get("/api/history")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 12
    assert [p["month"] for p in body[:3]] == ["Jan", "Feb", "Mar"]


def test_compute_bill_slab_boundaries_direct():
    # 100 units: entirely in the first slab (rate 5.0)
    low = compute_bill(100)
    assert low["energy_charge"] == 500.0
    assert len(low["breakdown"]) == 1

    # 250 units: 100 @ 5.0 + 150 @ 10.0
    mid = compute_bill(250)
    assert mid["energy_charge"] == 100 * 5.0 + 150 * 10.0
    assert len(mid["breakdown"]) == 2

    # 0 units: no energy charge, but fixed charge + duty still apply
    zero = compute_bill(0)
    assert zero["energy_charge"] == 0
    assert zero["total"] == round(120 * 1.16, 2)
