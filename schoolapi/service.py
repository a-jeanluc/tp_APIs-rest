from datetime import datetime
from typing import get_args

from .models import Attendance, Day, Student, StudentInfo


def attendance(students: list[Student], now: datetime, inside: bool) -> Attendance:
    day = get_args(Day)[now.weekday()]
    hour = now.strftime("%H:%M")
    selected = []
    for student in students:
        slot = next(s for s in student.planning if s.jour == day)
        # Avec HH:MM sur 5 caractères, l'ordre alphabétique suit l'ordre horaire.
        present = slot.arrivee is not None and slot.arrivee <= hour < slot.depart
        if present == inside:
            selected.append(StudentInfo.model_validate(student, from_attributes=True))
    return Attendance(nombre=len(selected), etudiants=selected)
