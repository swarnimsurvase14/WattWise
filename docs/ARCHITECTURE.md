# Architecture (target)

React PWA → FastAPI → PostgreSQL → ML service (forecast, anomaly) + LLM agent (RAG, tools, OCR)

**Current state:** the ML service box in that diagram is implemented and
tested as its own FastAPI app in `ml/` (`POST /forecast`, `POST /anomaly`),
but nothing calls it yet — the backend box doesn't exist. See `ml/README.md`
for the service's own API, model-selection logic, and integration notes.

## API contract (planned)
| Method | Path | Purpose | Backed by |
|---|---|---|---|
| GET | /api/appliances | list appliances | planned backend |
| POST/PUT/DELETE | /api/appliances | manage appliances | planned backend |
| GET | /api/bill/estimate | tariff-engine bill for current usage | planned backend |
| GET | /api/history | monthly units history | planned backend |
| GET | /api/forecast | next-N-month forecast | planned backend, proxying `ml/`'s `POST /forecast` |
| GET | /api/usage/anomalies | flagged unusual months | planned backend, proxying `ml/`'s `POST /anomaly` (not in the original contract — added once anomaly detection was built) |
| POST | /api/copilot | chat question with user context | planned backend + LLM agent |
| POST | /api/bill/extract | bill image/PDF → structured fields | planned backend + vision model |

The frontend already calls these through `frontend/src/api/client.js`, currently mocked.
