from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import PositiveInt

from .dependencies import get_service
from .dtomodels import SchoolCreate, StudentCreate
from .links import (
    Index, LinkedAttendance, LinkedSchool, LinkedStudent, Resource, school_links,
)
from .service import SchoolService

router = APIRouter()
Service = Annotated[SchoolService, Depends(get_service)]
NOT_FOUND = {404: {"description": "École introuvable"}}


def received_at(request: Request) -> datetime:
    return request.state.received_at


@router.get("/", summary="Découvrir l'API")
def index(request: Request) -> Index:
    return Index(
        name=request.app.title,
        version=request.app.version,
        resources=[
            Resource(uri="school", url=request.url_for("create_school").path, method="POST")
        ],
    )


@router.post("/school", status_code=201, summary="Créer une école",
             response_description="École créée et actions disponibles")
def create_school(request: Request, data: SchoolCreate, service: Service) -> LinkedSchool:
    school = service.create_school(data)
    return LinkedSchool(**school.model_dump(), resources=school_links(request, school.school_id))


@router.post("/school/{school_id}/student", status_code=201, responses=NOT_FOUND,
             summary="Inscrire un étudiant", response_description="Étudiant inscrit")
def create_student(
    request: Request, school_id: PositiveInt, data: StudentCreate, service: Service
) -> LinkedStudent:
    """Fournir sept jours distincts et deux heures au format HH:MM ou deux valeurs null."""
    student = service.create_student(school_id, data)
    return LinkedStudent(**student.model_dump(), resources=school_links(request, school_id))


@router.get("/school/{school_id}/in", responses=NOT_FOUND, summary="Lister les présents",
            response_description="Présents à la réception de la requête")
def students_in(
    request: Request, school_id: PositiveInt, service: Service, now: datetime = Depends(received_at)
) -> LinkedAttendance:
    """L'heure d'arrivée est incluse et l'heure de départ est exclue."""
    result = service.attendance(school_id, now, inside=True)
    return LinkedAttendance(**result.model_dump(), resources=school_links(request, school_id))


@router.get("/school/{school_id}/out", responses=NOT_FOUND, summary="Lister les absents",
            response_description="Absents à la réception de la requête")
def students_out(
    request: Request, school_id: PositiveInt, service: Service, now: datetime = Depends(received_at)
) -> LinkedAttendance:
    """Inclut les étudiants sans cours aujourd'hui, ceux qui ne sont pas arrivés et ceux déjà partis."""
    result = service.attendance(school_id, now, inside=False)
    return LinkedAttendance(**result.model_dump(), resources=school_links(request, school_id))
