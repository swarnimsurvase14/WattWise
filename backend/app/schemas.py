from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ApplianceIn(BaseModel):
    room: str
    name: str
    watts: float = Field(ge=0)
    hours: float = Field(ge=0, le=24)


class ApplianceUpdate(BaseModel):
    room: Optional[str] = None
    name: Optional[str] = None
    watts: Optional[float] = Field(default=None, ge=0)
    hours: Optional[float] = Field(default=None, ge=0, le=24)


class ApplianceOut(ApplianceIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kwh: float


class RoomUsage(BaseModel):
    room: str
    kwh: float


class BillBreakdownRow(BaseModel):
    range: str
    units: float
    rate: float
    cost: float


class BillEstimate(BaseModel):
    units: float
    energy_charge: float
    fixed_charge: float
    duty: float
    total: float
    breakdown: List[BillBreakdownRow]
    co2_kg: float


class HistoryPoint(BaseModel):
    month: str
    units: float


class CopilotRequest(BaseModel):
    question: str


class CopilotResponse(BaseModel):
    answer: str


class BillExtractResponse(BaseModel):
    consumer: str
    period: str
    units: float
    slab: str
    amount: float
