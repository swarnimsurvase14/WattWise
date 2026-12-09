"""WattWise backend — FastAPI service per docs/ARCHITECTURE.md.

Owns appliances, the tariff engine, and stored bill history; proxies
forecasting/anomaly-detection to the ml/ service. This is what
frontend/src/api/client.js is meant to call once wired up (see that
file's comments and backend/README.md's "Wiring the frontend" section).

Run:
    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .db import get_db, init_db
from .routers import appliances, bill, copilot, forecast
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db: Session = next(get_db())
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="WattWise Backend",
    description="Appliance CRUD, tariff engine, bill history; proxies forecast/anomaly to ml/.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    # Both hostnames, since browsers treat localhost and 127.0.0.1 as
    # different origins even though Vite's dev server answers on both.
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(appliances.router)
app.include_router(bill.router)
app.include_router(forecast.router)
app.include_router(copilot.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
