import json
from sqlite3 import Connection

from .models import School, Student, StudentCreate


class Repository:
    def __init__(self, db: Connection):
        self.db = db

    def add_school(self, name: str) -> School:
        with self.db:
            row = self.db.execute("INSERT INTO schools(nom) VALUES (?)", (name,))
        return School(school_id=row.lastrowid, nom=name)

    def exists(self, school_id: int) -> bool:
        query = "SELECT 1 FROM schools WHERE school_id = ?"
        return self.db.execute(query, (school_id,)).fetchone() is not None

    def add_student(self, school_id: int, data: StudentCreate) -> Student:
        values = data.model_dump()
        with self.db:
            row = self.db.execute(
                "INSERT INTO students(school_id, nom, prenom, planning) VALUES (?, ?, ?, ?)",
                (school_id, data.nom, data.prenom, json.dumps(values["planning"])),
            )
        return Student(student_id=row.lastrowid, school_id=school_id, **values)

    def students(self, school_id: int) -> list[Student]:
        rows = self.db.execute(
            "SELECT * FROM students WHERE school_id = ? ORDER BY student_id", (school_id,)
        )
        return [Student.model_validate({**row, "planning": json.loads(row["planning"])})
                for row in rows]
