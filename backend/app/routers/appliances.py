from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..energy import monthly_kwh
from ..models import Appliance
from ..schemas import ApplianceIn, ApplianceOut, ApplianceUpdate
from ..seed import reset_appliances

router = APIRouter(prefix="/api/appliances", tags=["appliances"])


def _to_out(a: Appliance) -> ApplianceOut:
    return ApplianceOut(
        id=a.id, room=a.room, name=a.name, watts=a.watts, hours=a.hours,
        kwh=round(monthly_kwh(a), 1),
    )


@router.get("", response_model=list[ApplianceOut])
def list_appliances(db: Session = Depends(get_db)):
    return [_to_out(a) for a in db.query(Appliance).order_by(Appliance.id).all()]


@router.post("", response_model=ApplianceOut, status_code=201)
def create_appliance(payload: ApplianceIn, db: Session = Depends(get_db)):
    a = Appliance(**payload.model_dump())
    db.add(a)
    db.commit()
    db.refresh(a)
    return _to_out(a)


@router.put("/{appliance_id}", response_model=ApplianceOut)
def update_appliance(appliance_id: int, payload: ApplianceUpdate, db: Session = Depends(get_db)):
    a = db.get(Appliance, appliance_id)
    if a is None:
        raise HTTPException(status_code=404, detail="appliance not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(a, field, value)
    db.commit()
    db.refresh(a)
    return _to_out(a)


@router.delete("/{appliance_id}", status_code=204)
def delete_appliance(appliance_id: int, db: Session = Depends(get_db)):
    a = db.get(Appliance, appliance_id)
    if a is None:
        raise HTTPException(status_code=404, detail="appliance not found")
    db.delete(a)
    db.commit()


@router.post("/reset", response_model=list[ApplianceOut])
def reset(db: Session = Depends(get_db)):
    """Matches the frontend's "Reset sample data" button (store.jsx:reset)."""
    reset_appliances(db)
    return [_to_out(a) for a in db.query(Appliance).order_by(Appliance.id).all()]
