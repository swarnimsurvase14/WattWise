def test_copilot_high_usage_question_names_top_appliance(client):
    r = client.post("/api/copilot", json={"question": "why is my bill so high?"})
    assert r.status_code == 200
    answer = r.json()["answer"]
    assert "Air Conditioner" in answer  # the seeded top consumer


def test_copilot_savings_question(client):
    r = client.post("/api/copilot", json={"question": "how can I save energy?"})
    assert "What-if" in r.json()["answer"]


def test_copilot_slab_question(client):
    r = client.post("/api/copilot", json={"question": "will I cross a slab?"})
    assert "slab" in r.json()["answer"].lower()


def test_copilot_generic_question_gets_placeholder_notice(client):
    r = client.post("/api/copilot", json={"question": "hello"})
    assert "placeholder" in r.json()["answer"].lower()


def test_bill_extract_stub_returns_fixed_shape(client):
    r = client.post(
        "/api/bill/extract",
        files={"file": ("bill.pdf", b"not a real pdf", "application/pdf")},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["units"] == 236
    assert body["slab"] == "101-300"
