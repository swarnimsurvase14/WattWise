"""Slab tariff engine — direct port of frontend/src/lib/tariff.js.

Illustrative rates, not an official tariff card (same caveat as the
frontend version); swap TARIFF for a real state/utility rate structure
(e.g. MSEDCL) when this stops being a student project.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Slab:
    up_to: float  # float("inf") for the last, open-ended slab
    rate: float


@dataclass
class Tariff:
    slabs: List[Slab]
    fixed_charge: float
    duty_percent: float


TARIFF = Tariff(
    slabs=[
        Slab(100, 5.0),
        Slab(300, 10.0),
        Slab(500, 14.0),
        Slab(float("inf"), 16.0),
    ],
    fixed_charge=120.0,
    duty_percent=16.0,
)

CO2_KG_PER_KWH = 0.82  # approx. India grid average


def compute_bill(units: float, tariff: Tariff = TARIFF) -> dict:
    remaining = units
    prev = 0.0
    energy_charge = 0.0
    breakdown = []

    for s in tariff.slabs:
        in_slab = max(0.0, min(remaining, s.up_to - prev))
        if in_slab > 0:
            cost = in_slab * s.rate
            energy_charge += cost
            upper = "+" if s.up_to == float("inf") else str(int(s.up_to))
            breakdown.append(
                {
                    "range": f"{int(prev) + 1}-{upper}",
                    "units": round(in_slab, 2),
                    "rate": s.rate,
                    "cost": round(cost, 2),
                }
            )
        remaining -= in_slab
        prev = s.up_to
        if remaining <= 0:
            break

    subtotal = energy_charge + tariff.fixed_charge
    duty = subtotal * tariff.duty_percent / 100
    return {
        "energy_charge": round(energy_charge, 2),
        "fixed_charge": tariff.fixed_charge,
        "duty": round(duty, 2),
        "total": round(subtotal + duty, 2),
        "breakdown": breakdown,
    }
