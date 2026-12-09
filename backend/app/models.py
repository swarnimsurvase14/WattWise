"""ORM models.

Mirrors the shapes the frontend already works with, so the API layer
barely has to reshape anything:
- Appliance <-> frontend/src/data/mock.js:initialAppliances / store.jsx
- MonthlyUsage <-> frontend/src/data/mock.js:history
"""

from __future__ import annotations

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class Appliance(Base):
    __tablename__ = "appliances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    watts: Mapped[float] = mapped_column(Float, nullable=False)
    hours: Mapped[float] = mapped_column(Float, nullable=False)  # hours of use per day


class MonthlyUsage(Base):
    __tablename__ = "monthly_usage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Chronological position, oldest first (0, 1, 2, ...) — the source of
    # truth for ordering, since "month" alone repeats every year.
    seq: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    month: Mapped[str] = mapped_column(String(16), nullable=False)  # e.g. "Jan"
    units: Mapped[float] = mapped_column(Float, nullable=False)  # billed kWh that month
