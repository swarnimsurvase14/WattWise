from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..energy import total_kwh
from ..models import Appliance, MonthlyUsage
from ..schemas import BillEstimate, HistoryPoint
from ..tariff import CO2_KG_PER_KWH, compute_bill

router = APIRouter(prefix="/api", tags=["bill"])


@router.get("/bill/estimate", response_model=BillEstimate)
def bill_estimate(db: Session = Depends(get_db)):
    """Bill for the current appliance set (not a stored historical month)."""
    appliances = db.query(Appliance).all()
    units = total_kwh(appliances)
    bill = compute_bill(units)
    return BillEstimate(units=round(units, 1), co2_kg=round(units * CO2_KG_PER_KWH, 1), **bill)


@router.get("/history", response_model=list[HistoryPoint])
def history(db: Session = Depends(get_db)):
    rows = db.query(MonthlyUsage).order_by(MonthlyUsage.seq).all()
    return [HistoryPoint(month=r.month, units=r.units) for r in rows]
