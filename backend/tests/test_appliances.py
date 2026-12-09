def test_list_appliances_seeded(client):
    r = client.get("/api/appliances")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 11  # matches seed.INITIAL_APPLIANCES
    assert all("kwh" in a for a in body)


def test_create_update_delete_appliance(client):
    r = client.post("/api/appliances", json={"room": "Study", "name": "Desk Lamp", "watts": 15, "hours": 4})
    assert r.status_code == 201
    created = r.json()
    assert created["kwh"] == round((15 / 1000) * 4 * 30, 1)

    r2 = client.put(f"/api/appliances/{created['id']}", json={"hours": 8})
    assert r2.status_code == 200
    assert r2.json()["hours"] == 8
    assert r2.json()["watts"] == 15  # unchanged fields stay put

    r3 = client.delete(f"/api/appliances/{created['id']}")
    assert r3.status_code == 204
    assert client.get(f"/api/appliances").json()
    ids = [a["id"] for a in client.get("/api/appliances").json()]
    assert created["id"] not in ids


def test_update_missing_appliance_404(client):
    r = client.put("/api/appliances/99999", json={"hours": 2})
    assert r.status_code == 404


def test_delete_missing_appliance_404(client):
    r = client.delete("/api/appliances/99999")
    assert r.status_code == 404


def test_reset_restores_sample_data(client):
    client.post("/api/appliances", json={"room": "Study", "name": "Extra", "watts": 10, "hours": 1})
    assert len(client.get("/api/appliances").json()) == 12

    r = client.post("/api/appliances/reset")
    assert r.status_code == 200
    assert len(r.json()) == 11


def test_create_rejects_invalid_hours(client):
    r = client.post("/api/appliances", json={"room": "X", "name": "Y", "watts": 100, "hours": 30})
    assert r.status_code == 422
