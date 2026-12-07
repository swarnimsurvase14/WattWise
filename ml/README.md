# ML service

Bill forecasting and usage-anomaly detection for WattWise, as a standalone
FastAPI service. Implements the forecasting/anomaly-detection roadmap item
from the root README — this is no longer just a planned component.

## Status

| Piece | Status |
|---|---|
| Forecasting (3 tiers, auto-selected by history length) | ✅ implemented, tested |
| Anomaly detection (2 tiers) | ✅ implemented, tested |
| Backtest / MAPE evaluation | ✅ `scripts/evaluate.py` |
| Wired into `backend/` or `frontend/src/api/client.js` | ⬜ not yet — `backend/` doesn't exist yet. See "Integration" below. |

## Run it

```bash
cd ml
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

```bash
curl -s -X POST http://localhost:8001/forecast -H "Content-Type: application/json" -d '{
  "history": [
    {"month":"Jan","units":205},{"month":"Feb","units":198},{"month":"Mar","units":242},
    {"month":"Apr","units":331},{"month":"May","units":402},{"month":"Jun","units":371},
    {"month":"Jul","units":318},{"month":"Aug","units":305},{"month":"Sep","units":322},
    {"month":"Oct","units":281},{"month":"Nov","units":236},{"month":"Dec","units":214}
  ],
  "horizon": 3
}'
```

Tests: `pytest` (20 tests: model correctness, API contract, edge cases).
Backtest report: `python scripts/evaluate.py` (rolling-origin MAPE comparison
across all three forecast tiers on synthetic multi-year data).

## API

### `POST /forecast`

```jsonc
// request
{ "history": [{"month": "Jan", "units": 205}, ...], "horizon": 3 }
// response
{
  "forecast": [{"month": "Jan", "units": 290.7, "low": 213.2, "high": 325.7}, ...],
  "model_used": "xgboost",
  "notes": "XGBoost lag-feature model, fit on 12 months of history. ..."
}
```

Same `{month, units, low, high}` shape the frontend's placeholder forecast
(`frontend/src/lib/energy.js:forecast`) already returns, so swapping it in
is a drop-in once `backend/` (or the frontend directly, in dev) calls this
service instead.

### `POST /anomaly`

```jsonc
// request
{ "history": [{"month": "Jan", "units": 205}, ...] }
// response
{
  "anomalies": [
    {"month": "Apr", "units": 331, "is_anomaly": true, "severity": 1.0,
     "reason": "37% above the recent trend (up 116 kWh vs. the prior 3-month average)"},
    ...
  ],
  "model_used": "isolation-forest"
}
```

Not yet in `docs/ARCHITECTURE.md`'s original API table (that only lists
`/api/forecast`) — add `/api/usage/anomalies` there when the backend proxies
this through, since the roadmap did call for anomaly detection.

### `GET /health`

Liveness check, `{"status": "ok"}`.

## Model selection

A household's real bill history starts at zero and grows one point a
month, so the service has to produce *something reasonable* at every
stage rather than demanding years of data upfront. `app/forecasting.py`
picks a tier by how much history is available, and falls back a tier on
any fit failure instead of erroring:

| History available | Model | Why |
|---|---|---|
| < 12 months | Seasonal-naive baseline (`app/models/baseline.py`) | Same idea as the old frontend placeholder (recent average + trend), upgraded to adjust by last year's same month once one cycle exists. Always works, even on 3 points. |
| 12–23 months | XGBoost (`app/models/ml_model.py`) | Lag features (t-1, t-2, t-3) + calendar (month sin/cos), quantile regression for the low/high band, forecast recursively. Needs a full year so the month-of-year feature means something. |
| ≥ 24 months | Holt-Winters (`app/models/statistical.py`) | Triple exponential smoothing with an additive yearly seasonal component. Needs 2 full cycles to fit a seasonal term safely. |

**Why Holt-Winters instead of Prophet** (the root README's roadmap says
"Prophet/XGBoost"): Prophet needs a compiled Stan backend, which is heavy
and can be flaky to install in sandboxed/CI environments, for a job that,
with a single monthly series and one seasonal period, Holt-Winters already
covers well. If the project later wants Prophet specifically — holiday
effects, multiple seasonalities, uncertainty via MCMC — `statistical.py`
is the one module to swap; nothing else depends on its internals, only on
`forecast_statistical(history, horizon) -> {forecast, model_used}`.

### Anomaly detection

| History available | Model | Why |
|---|---|---|
| ≥ 8 months | Isolation Forest (`app/models/anomaly.py`) on seasonally-adjusted residuals | Compares each month to its own prior occurrences (not a flat trailing average, so legitimate seasonal swings like the April→May AC ramp-up aren't flagged) |
| < 8 months | Median-absolute-deviation z-score | Isolation Forest is unreliable on a handful of samples; MAD degrades more gracefully |

## Why synthetic data for development

The repo's real sample history (`frontend/src/data/mock.js`) is 12 points —
one calendar year. That's enough to render a chart but not enough to
validate *seasonality* against: there's no second July to check a July
prediction against. `app/data.py:generate_synthetic_history()` generates
multi-year histories with a designed-in trend + seasonal shape + noise, used
only by `tests/` and `scripts/evaluate.py`. At request time the service
always forecasts whatever history the caller actually sends — real or
synthetic makes no difference to `/forecast` and `/anomaly` themselves.

## Integration (next steps)

This service is standalone on purpose — `backend/` doesn't exist yet. Two
ways to wire it in, in order of how the roadmap is sequenced:

1. **Short term / dev**: point `frontend/src/api/client.js`'s
   `fetchHistory`/forecast call directly at `http://localhost:8001` behind
   a feature flag, to see real model output in the Forecast page before
   the backend exists.
2. **Intended end state**: the FastAPI `backend/` service proxies
   `GET /api/forecast` to this service's `POST /forecast` (per
   `docs/ARCHITECTURE.md`'s "React PWA → FastAPI → ... → ML service"
   diagram), so the frontend only ever talks to one backend origin and
   this service's URL stays an internal deployment detail. Also add an
   `/api/usage/anomalies` route there for `POST /anomaly`.

Either way, the response shape here was built to match what
`frontend/src/pages/Forecast.jsx` already expects, so no frontend changes
should be needed beyond swapping the data source.
