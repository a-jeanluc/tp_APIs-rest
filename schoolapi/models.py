"""Objets métier indépendants de FastAPI et de SQLite."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal, get_args

Day = Literal["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
DAYS = get_args(Day)  # Même ordre que datetime.weekday(), lundi = 0.


@dataclass
class School:
    school_id: int
    nom: str


@dataclass
class Schedule:
    jour: Day
    arrivee: str | None
    depart: str | None

    def includes(self, hour: str) -> bool:
        """Les heures au format HH:MM se comparent dans l'ordre chronologique."""
        if self.arrivee is None or self.depart is None:
            return False
        return self.arrivee <= hour < self.depart


@dataclass
class Student:
    student_id: int
    school_id: int
    nom: str
    prenom: str
    planning: list[Schedule]

    def is_present(self, now: datetime) -> bool:
        day = DAYS[now.weekday()]
        slot = next(s for s in self.planning if s.jour == day)
        return slot.includes(now.strftime("%H:%M"))
