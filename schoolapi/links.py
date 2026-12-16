"""Représentations HTTP et liens de navigation de l'API."""

from typing import Literal

from fastapi import Request
from pydantic import BaseModel

from .dtomodels import Attendance, SchoolResponse, StudentResponse


class Resource(BaseModel):
    uri: str
    url: str
    method: Literal["GET", "POST"]


class Index(BaseModel):
    name: str
    version: str
    resources: list[Resource]


class LinkedSchool(SchoolResponse):
    resources: list[Resource]


class LinkedStudent(StudentResponse):
    resources: list[Resource]


class LinkedAttendance(Attendance):
    resources: list[Resource]


def school_links(request: Request, school_id: int) -> list[Resource]:
    """FastAPI retrouve chaque chemin à partir du nom de la route."""
    return [
        Resource(
            uri=uri,
            url=request.url_for(route, school_id=school_id).path,
            method=method,
        )
        for uri, route, method in (
            ("student", "create_student", "POST"),
            ("in", "students_in", "GET"),
            ("out", "students_out", "GET"),
        )
    ]
