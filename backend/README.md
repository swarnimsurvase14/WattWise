# Backend

FastAPI service: appliance CRUD, the slab tariff engine, stored bill
history, and a proxy to the `ml/` service for forecasting/anomaly
detection. This is the piece the root README's roadmap called "planned" —
it's now implemented (SQLite-backed, tested).

## Status

| Piece | Status |
|---|---|
| Appliance CRUD + reset | ✅ implemented, tested |
| Tariff engine (slab billing) | ✅ ported from `frontend/src/lib/tariff.js`, tested |
| Bill history storage | ✅ SQLite, seeded with the same data as `frontend/src/data/mock.js` |
| Forecast / anomaly proxy to `ml/` | ✅ implemented, tested (mocked ml calls; see "Running both services" for a real end-to-end check) |
| AI Copilot | 🟡 still a placeholder — logic moved server-side (now computed from real stored data instead of a hardcoded example), but it's not an LLM yet |
| Bill OCR | 🟡 still a stub — fixed response, no vision model wired up |
| Frontend wired to this backend | ✅ `frontend/src/api/client.js` now calls these endpoints for history/forecast/anomalies/copilot/bill-extract (see root README) |

## Run it

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

A `wattwise.db` SQLite file is created next to wherever you run this from,
seeded automatically on first boot with the same 11 appliances and 12
months of history the frontend's mocks always used. Delete the file to
reset everything (re-seeds on next startup), or call `POST /api/appliances/reset`
to just restore the sample appliances.

Set `DATABASE_URL` to point at Postgres instead (e.g.
`postgresql://user:pass@localhost/wattwise`) — nothing else needs to change.

Tests: `pytest` (19 tests). The forecast/anomaly proxy tests mock the ml
service call (`httpx.post`), so they don't need `ml/` running; see below
for a real end-to-end check.

## Running both services together

The backend proxies to `ml/` rather than reimplementing its models, so for
real (non-mocked) forecasts you need both running:

```bash
# terminal 1
cd ml && uvicorn app.main:app --port 8001

# terminal 2
cd backend && uvicorn app.main:app --port 8000
```

Then `curl http://localhost:8000/api/forecast` returns a real model
forecast computed from whatever's in `backend`'s database, not canned
data. If the ml service isn't running, this endpoint returns `503` with a
message telling you so, rather than silently faking a result.

`ML_SERVICE_URL` env var overrides the ml service's address (default
`http://localhost:8001`).

## API

Matches `docs/ARCHITECTURE.md`'s contract table:

| Method | Path | Notes |
|---|---|---|
| GET | `/api/appliances` | includes computed `kwh` per appliance |
| POST | `/api/appliances` | |
| PUT | `/api/appliances/{id}` | partial update |
| DELETE | `/api/appliances/{id}` | |
| POST | `/api/appliances/reset` | restores the 11 seeded sample appliances |
| GET | `/api/bill/estimate` | tariff-engine bill for the *current* appliance set |
| GET | `/api/history` | stored monthly units, oldest first |
| GET | `/api/forecast?horizon=3` | proxies to `ml/`'s `POST /forecast` |
| GET | `/api/usage/anomalies` | proxies to `ml/`'s `POST /anomaly` (not in the original planned table — added once `ml/` built anomaly detection) |
| POST | `/api/copilot` | placeholder reply, computed from real stored data |
| POST | `/api/bill/extract` | placeholder, fixed response regardless of the uploaded file |
| GET | `/health` | liveness check |

## Why the copilot/bill-extract logic moved here instead of staying in the frontend

The frontend's old `src/api/client.js` had the copilot's canned replies and
the bill-extract's fixed response hardcoded in JavaScript, with the
frontend itself assembling a `context` object (top appliance, projected
units) to feed the canned logic. That's backwards for a backend
migration: the frontend shouldn't need to compute billing context just to
ask a question about it. Moving the (still-placeholder) logic here means
the frontend only ever sends a question string or a file, and the real
LLM/OCR work that eventually replaces these (roadmap items 4 and 5) only
touches `app/routers/copilot.py` — nothing in the frontend has to change
again when that happens.
