# Architecture (target)

React PWA → FastAPI → PostgreSQL → ML service (forecast, anomaly) + LLM agent (RAG, tools, OCR)

## API contract (planned)
| Method | Path | Purpose |
|---|---|---|
| GET | /api/appliances | list appliances |
| POST/PUT/DELETE | /api/appliances | manage appliances |
| GET | /api/bill/estimate | tariff-engine bill for current usage |
| GET | /api/history | monthly units history |
| GET | /api/forecast | next-N-month forecast |
| POST | /api/copilot | chat question with user context |
| POST | /api/bill/extract | bill image/PDF → structured fields |

The frontend already calls these through `frontend/src/api/client.js`, currently mocked.
