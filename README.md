# WattWise ⚡

An AI-powered household energy copilot. Track appliance-level usage, get accurate slab-based bill estimates, forecast next month's bill, simulate savings, and (coming soon) ask an LLM assistant about your own data.

> Evolution of the CEP project *"Energy Monitoring Website for Saving Electricity"* (PCCE, Computer Engineering, A.Y. 2024-25).

**Status:** frontend complete with mock data. ML service (forecasting + anomaly detection) is built and tested as a standalone FastAPI service, not yet wired in. Backend is still planned (see roadmap).

## Features
| Feature | Status |
|---|---|
| Dashboard (usage by room, top appliances, bill breakdown, CO₂) | ✅ |
| Rooms & appliances editor with live recalculation | ✅ |
| Slab tariff engine (illustrative rates) | ✅ (frontend; moves to backend) |
| ML forecasting service (baseline / XGBoost / Holt-Winters, auto-selected by history length) | ✅ standalone, tested — see `ml/README.md` |
| ML anomaly detection service (Isolation Forest / MAD) | ✅ standalone, tested — see `ml/README.md` |
| Bill forecast (frontend page) | 🟡 still on the old placeholder model — not yet wired to the ML service |
| What-if simulator | 🟡 rule-based |
| AI Copilot chat | 🟡 UI only, canned replies |
| Bill upload + OCR | 🟡 UI only |
| FastAPI backend + database | ⬜ planned |
| LLM copilot (RAG + tool calling) | ⬜ planned |

## Tech stack
- **Frontend:** React 18, Vite, React Router, Recharts
- **ML service:** FastAPI, XGBoost, statsmodels (Holt-Winters), scikit-learn (Isolation Forest) — see `ml/README.md`
- **Planned backend:** FastAPI, PostgreSQL/SQLite
- **Planned AI:** LLM + RAG (copilot), vision model (bill OCR)

## Project structure
```
wattwise/
├── frontend/        React app (pages, components, lib, api client, mock data)
│   └── src/api/client.js   single integration point for the backend
├── backend/         FastAPI service (planned)
├── ml/              Forecasting & anomaly detection — implemented, standalone FastAPI service (see ml/README.md)
└── docs/            Architecture and roadmap
```

## Run locally
```bash
cd frontend
npm install
npm run dev
```
Build: `npm run build`. Set `VITE_API_URL` once the backend exists.

## Roadmap
1. Tariff engine + database + REST API
2. Connect frontend to API (replace mocks in `src/api/client.js`)
3. ~~Forecasting and anomaly detection~~ — ML service built (`ml/`); needs wiring through the backend once it exists
4. LLM copilot with RAG over user data
5. Bill OCR
6. Evaluation (forecast MAPE ✅ done for the ML service, see `ml/scripts/evaluate.py`; OCR accuracy, copilot Q&A set still pending)

## Notes
Tariff slabs and the CO₂ factor are illustrative placeholders, not official figures.

## License
MIT
