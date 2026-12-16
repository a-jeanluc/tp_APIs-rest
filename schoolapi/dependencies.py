from sqlite3 import Connection

from fastapi import Depends

from .db import get_db
from .repos import SchoolRepository, StudentRepository
from .service import SchoolService


def get_service(db: Connection = Depends(get_db)) -> SchoolService:
    """Les deux repositories partagent la connexion de la requête."""
    return SchoolService(SchoolRepository(db), StudentRepository(db))
