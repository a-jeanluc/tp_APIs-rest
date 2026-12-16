from datetime import datetime
from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import PositiveInt

from .db import get_db
from .models import Attendance, School, SchoolCreate, Student, StudentCreate
from .repos import Repository
from .service import attendance

router = APIRouter(prefix="/school")


def repository(db: Connection = Depends(get_db)):
    return Repository(db)


def existing_school(school_id: PositiveInt, repo: Repository = Depends(repository)):
    if not repo.exists(school_id):
        raise HTTPException(404, "École introuvable")
    return repo


def received_at(request: Request) -> datetime:
    return request.state.received_at


@router.post("", status_code=201)
def create_school(data: SchoolCreate, repo: Repository = Depends(repository)) -> School:
    return repo.add_school(data.nom)


@router.post("/{school_id}/student", status_code=201)
def create_student(school_id: PositiveInt, data: StudentCreate,
                   repo: Repository = Depends(existing_school)) -> Student:
    return repo.add_student(school_id, data)


@router.get("/{school_id}/in")
def students_in(school_id: PositiveInt, now: datetime = Depends(received_at),
                repo: Repository = Depends(existing_school)) -> Attendance:
    return attendance(repo.students(school_id), now, inside=True)


@router.get("/{school_id}/out")
def students_out(school_id: PositiveInt, now: datetime = Depends(received_at),
                 repo: Repository = Depends(existing_school)) -> Attendance:
    return attendance(repo.students(school_id), now, inside=False)
