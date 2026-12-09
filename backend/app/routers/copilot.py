"""POST /api/copilot and POST /api/bill/extract.

Both are still placeholders — real LLM copilot (RAG + tool calling) and
real OCR are roadmap items 4 and 5 in the root README, not built yet. What
moved here is *where* the placeholder lives: the canned-reply logic that
used to sit in frontend/src/api/client.js:askCopilot, hardcoded against a
`context` object the frontend had to assemble itself, now lives server
-side and computes that context from the real stored appliances/tariff —
so swapping this for a real LLM later only touches this one file, and the
frontend keeps calling the same endpoint either way.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.orm import Session

from ..db import get_db
from ..energy import monthly_kwh, total_kwh
from ..models import Appliance
from ..schemas import BillExtractResponse, CopilotRequest, CopilotResponse
from ..tariff import compute_bill

router = APIRouter(prefix="/api", tags=["copilot"])


def _ranked_appliances(db: Session):
    appliances = db.query(Appliance).all()
    units = total_kwh(appliances) or 1.0
    ranked = sorted(
        ({"name": a.name, "kwh": monthly_kwh(a)} for a in appliances),
        key=lambda a: a["kwh"],
        reverse=True,
    )
    for a in ranked:
        a["share"] = round(a["kwh"] / units * 100)
    return ranked, units


@router.post("/copilot", response_model=CopilotResponse)
def copilot(req: CopilotRequest, db: Session = Depends(get_db)):
    ranked, units = _ranked_appliances(db)
    q = req.question.lower()

    if not ranked:
        return CopilotResponse(answer="Add some appliances first so I have usage data to answer from.")

    top = ranked[0]
    if "high" in q or "why" in q:
        answer = (
            f"Your biggest consumer is the {top['name']} "
            f"(~{top['kwh']:.0f} kWh/month, {top['share']}% of usage). "
            f"Cutting its use by 1 hour/day would noticeably lower your bill."
        )
    elif "save" in q or "reduce" in q:
        answer = (
            "Try the What-if page: raising AC temperature to 26°C and "
            "trimming 1 hour of runtime typically saves 10-15% on cooling energy."
        )
    elif "slab" in q:
        answer = (
            f"You're projected at ~{units:.0f} units this month. "
            f"Staying under 300 units keeps you out of the higher slab."
        )
    else:
        answer = (
            "This is still a placeholder reply (no LLM wired up yet) but it's now "
            "computed from your real stored appliance data, not a hardcoded example."
        )
    return CopilotResponse(answer=answer)


@router.post("/bill/extract", response_model=BillExtractResponse)
async def bill_extract(file: UploadFile):
    """Stub — no OCR model wired up yet (roadmap item 5). Reads the upload
    only to validate the endpoint actually receives a file; the returned
    fields are still fixed placeholders, same as the old frontend mock."""
    await file.read()
    return BillExtractResponse(
        consumer="Sample Consumer", period="Nov 2025", units=236, slab="101-300", amount=2064.4,
    )
