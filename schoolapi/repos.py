from sqlite3 import Connection

from .models import Schedule, School, Student


class SchoolRepository:
    def __init__(self, db: Connection):
        self.db = db

    def add_school(self, name: str) -> School:
        with self.db:
            row = self.db.execute("INSERT INTO schools(nom) VALUES (?)", (name,))
        return School(school_id=row.lastrowid, nom=name)

    def exists(self, school_id: int) -> bool:
        query = "SELECT 1 FROM schools WHERE school_id = ?"
        return self.db.execute(query, (school_id,)).fetchone() is not None


class StudentRepository:
    def __init__(self, db: Connection):
        self.db = db

    def add_student(
        self, school_id: int, nom: str, prenom: str, planning: list[Schedule]
    ) -> Student:
        if len(planning) != 7:
            raise ValueError("Le planning doit contenir sept jours.")

        # Une erreur sur un horaire annule aussi la création de l'étudiant.
        with self.db:
            row = self.db.execute(
                "INSERT INTO students(school_id, nom, prenom) VALUES (?, ?, ?)",
                (school_id, nom, prenom),
            )
            student_id = row.lastrowid
            self.db.executemany(
                "INSERT INTO schedules(student_id, jour, arrivee, depart) VALUES (?, ?, ?, ?)",
                [(student_id, s.jour, s.arrivee, s.depart) for s in planning],
            )
        return Student(student_id, school_id, nom, prenom, planning)

    def list_by_school(self, school_id: int) -> list[Student]:
        rows = self.db.execute(
            """
            SELECT s.student_id, s.nom, s.prenom, h.jour, h.arrivee, h.depart
            FROM students AS s
            JOIN schedules AS h ON h.student_id = s.student_id
            WHERE s.school_id = ?
            ORDER BY s.student_id, h.rowid
            """,
            (school_id,),
        )
        # La jointure produit une ligne par jour. Regrouper par étudiant.
        students: dict[int, Student] = {}
        for row in rows:
            student_id = row["student_id"]
            if student_id not in students:
                students[student_id] = Student(
                    student_id, school_id, row["nom"], row["prenom"], []
                )
            slot = Schedule(row["jour"], row["arrivee"], row["depart"])
            students[student_id].planning.append(slot)
        return list(students.values())
