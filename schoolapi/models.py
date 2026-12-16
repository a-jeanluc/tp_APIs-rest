from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Hour = Annotated[str, Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")]
Day = Literal["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


class SchoolCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nom: Name


class School(SchoolCreate):
    school_id: int


class Schedule(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jour: Day
    arrivee: Hour | None
    depart: Hour | None

    @model_validator(mode="after")
    def check_hours(self):
        if (self.arrivee is None) != (self.depart is None):
            raise ValueError("Renseigner les deux heures ou laisser les deux à null.")
        if self.arrivee is not None and self.arrivee >= self.depart:
            raise ValueError("Le départ doit suivre l'arrivée.")
        return self


class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nom: Name
    prenom: Name
    planning: list[Schedule] = Field(min_length=7, max_length=7)

    @model_validator(mode="after")
    def unique_days(self):
        if len({slot.jour for slot in self.planning}) != 7:
            raise ValueError("Chaque jour doit apparaître une seule fois.")
        return self


class Student(StudentCreate):
    school_id: int
    student_id: int


class StudentInfo(BaseModel):
    student_id: int
    nom: str
    prenom: str


class Attendance(BaseModel):
    nombre: int
    etudiants: list[StudentInfo]
