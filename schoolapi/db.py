import sqlite3
from pathlib import Path

DATABASE = Path(__file__).with_name("school.db")


def get_db():
    db = sqlite3.connect(DATABASE, check_same_thread=False)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS schools (
                school_id INTEGER PRIMARY KEY,
                nom TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                school_id INTEGER NOT NULL REFERENCES schools(school_id),
                nom TEXT NOT NULL,
                prenom TEXT NOT NULL,
                planning TEXT NOT NULL
            );
        """)
        yield db
    finally:
        db.close()
