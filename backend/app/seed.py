"""Seed data — identical to frontend/src/data/mock.js, so the first run of
the real backend shows the same numbers the frontend's mocks always did.
Only runs if the tables are empty (first boot, or after a reset).
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from .models import Appliance, MonthlyUsage

INITIAL_APPLIANCES = [
    {"room": "Bedroom", "name": "Air Conditioner (1.5 ton)", "watts": 1500, "hours": 3},
    {"room": "Bedroom", "name": "Ceiling Fan", "watts": 75, "hours": 10},
    {"room": "Bedroom", "name": "LED Bulb", "watts": 9, "hours": 6},
    {"room": "Kitchen", "name": "Refrigerator (compressor duty)", "watts": 150, "hours": 8},
    {"room": "Kitchen", "name": "Microwave", "watts": 1200, "hours": 0.5},
    {"room": "Kitchen", "name": "Mixer Grinder", "watts": 500, "hours": 0.3},
    {"room": "Living Room", "name": "Television (LED)", "watts": 100, "hours": 5},
    {"room": "Living Room", "name": "Ceiling Fan", "watts": 75, "hours": 10},
    {"room": "Living Room", "name": "Wi-Fi Router", "watts": 12, "hours": 24},
    {"room": "Bathroom", "name": "Water Heater (Geyser)", "watts": 2000, "hours": 0.5},
    {"room": "Bathroom", "name": "Exhaust Fan", "watts": 30, "hours": 1},
]

HISTORY = [
    {"month": "Jan", "units": 205}, {"month": "Feb", "units": 198},
    {"month": "Mar", "units": 242}, {"month": "Apr", "units": 331},
    {"month": "May", "units": 402}, {"month": "Jun", "units": 371},
    {"month": "Jul", "units": 318}, {"month": "Aug", "units": 305},
    {"month": "Sep", "units": 322}, {"month": "Oct", "units": 281},
    {"month": "Nov", "units": 236}, {"month": "Dec", "units": 214},
]


def seed_if_empty(db: Session) -> None:
    if db.query(Appliance).first() is None:
        db.add_all(Appliance(**a) for a in INITIAL_APPLIANCES)
    if db.query(MonthlyUsage).first() is None:
        db.add_all(MonthlyUsage(seq=i, **h) for i, h in enumerate(HISTORY))
    db.commit()


def reset_appliances(db: Session) -> None:
    """Used by POST /api/appliances/reset, matching the frontend's
    "Reset sample data" button (store.jsx:reset)."""
    db.query(Appliance).delete()
    db.add_all(Appliance(**a) for a in INITIAL_APPLIANCES)
    db.commit()
