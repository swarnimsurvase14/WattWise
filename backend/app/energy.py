"""Energy math — direct port of frontend/src/lib/energy.js (minus
`forecast`, which is now the whole job of the ml/ service, not a frontend
placeholder)."""

from __future__ import annotations

from typing import Iterable


def monthly_kwh(appliance) -> float:
    """appliance: anything with .watts and .hours (an ORM row or dict-like)."""
    watts = appliance.watts if hasattr(appliance, "watts") else appliance["watts"]
    hours = appliance.hours if hasattr(appliance, "hours") else appliance["hours"]
    return (watts / 1000) * hours * 30


def total_kwh(appliances: Iterable) -> float:
    return sum(monthly_kwh(a) for a in appliances)


def by_room(appliances: Iterable) -> list[dict]:
    totals: dict[str, float] = {}
    for a in appliances:
        room = a.room if hasattr(a, "room") else a["room"]
        totals[room] = totals.get(room, 0.0) + monthly_kwh(a)
    return [{"room": room, "kwh": round(kwh, 1)} for room, kwh in totals.items()]
