from datetime import datetime

from .dtomodels import (
    Attendance, SchoolCreate, SchoolResponse, StudentCreate, StudentInfo, StudentResponse,
)
from .repos import SchoolRepository, StudentRepository


class SchoolNotFound(Exception):
    """L'école demandée n'existe pas."""


class SchoolService:
    def __init__(self, schools: SchoolRepository, students: StudentRepository):
        self.schools = schools
        self.students = students

    def create_school(self, data: SchoolCreate) -> SchoolResponse:
        school = self.schools.add_school(data.nom)
        return SchoolResponse.model_validate(school, from_attributes=True)

    def require_school(self, school_id: int) -> None:
        if not self.schools.exists(school_id):
            raise SchoolNotFound("École introuvable")

    def create_student(self, school_id: int, data: StudentCreate) -> StudentResponse:
        self.require_school(school_id)
        student = self.students.add_student(
            school_id, data.nom, data.prenom, data.to_schedule_list()
        )
        return StudentResponse.model_validate(student, from_attributes=True)

    def attendance(self, school_id: int, now: datetime, *, inside: bool) -> Attendance:
        self.require_school(school_id)
        selected = [
            StudentInfo.model_validate(student, from_attributes=True)
            for student in self.students.list_by_school(school_id)
            if student.is_present(now) == inside
        ]
        return Attendance(nombre=len(selected), etudiants=selected)
