import sqlite3
from pathlib import Path

from .dtomodels import StudentCreate

DATABASE = Path(__file__).with_name("school.db")
SCHEMA = Path(__file__).with_name("schema.sql")
SCHEMA_VERSION = 1  # Première version numérotée du schéma SQLite.


def migrate_students(db: sqlite3.Connection):
    """Recopie les étudiants et convertit chaque planning JSON en sept lignes."""
    import json

    rows = db.execute("SELECT * FROM students_old")
    for row in rows:
        student = StudentCreate(
            nom=row["nom"], prenom=row["prenom"], planning=json.loads(row["planning"])
        )
        db.execute(
            "INSERT INTO students(student_id, school_id, nom, prenom) VALUES (?, ?, ?, ?)",
            (row["student_id"], row["school_id"], student.nom, student.prenom),
        )
        db.executemany(
            "INSERT INTO schedules(student_id, jour, arrivee, depart) VALUES (?, ?, ?, ?)",
            [(row["student_id"], s.jour, s.arrivee, s.depart) for s in student.planning],
        )
    db.execute("DROP TABLE students_old")


def init_db(db: sqlite3.Connection):
    if db.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION:
        return

    with db:
        # Une seule requête peut initialiser la base à la fois.
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == SCHEMA_VERSION:
            return
        if version != 0:
            raise RuntimeError("Version de la base non prise en charge.")

        columns = db.execute("PRAGMA table_info(students)").fetchall()
        legacy = any(column["name"] == "planning" for column in columns)
        if legacy:
            db.execute("ALTER TABLE students RENAME TO students_old")

        # executescript pourrait valider la transaction avant la fin de la migration.
        statement = ""
        for line in SCHEMA.read_text(encoding="utf-8").splitlines(keepends=True):
            statement += line
            if sqlite3.complete_statement(statement):
                db.execute(statement)
                statement = ""
        if statement.strip():
            raise ValueError("Instruction SQL incomplète dans schema.sql")

        if legacy:
            migrate_students(db)
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Une clé étrangère est invalide.")
        db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def get_db():
    db = sqlite3.connect(DATABASE, check_same_thread=False)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        init_db(db)
        yield db
    finally:
        db.close()
