CREATE TABLE IF NOT EXISTS schools (
    school_id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL CHECK (length(trim(nom)) > 0)
);

CREATE TABLE students (
    student_id INTEGER PRIMARY KEY,
    school_id INTEGER NOT NULL REFERENCES schools(school_id),
    nom TEXT NOT NULL CHECK (length(trim(nom)) > 0),
    prenom TEXT NOT NULL CHECK (length(trim(prenom)) > 0)
);

CREATE INDEX idx_students_school ON students(school_id);

CREATE TABLE schedules (
    student_id INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
    jour TEXT NOT NULL CHECK (jour IN (
        'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'
    )),
    arrivee TEXT,
    depart TEXT,
    PRIMARY KEY (student_id, jour),
    CHECK (
        (arrivee IS NULL AND depart IS NULL)
        OR (
            arrivee IS NOT NULL AND depart IS NOT NULL
            AND arrivee GLOB '[0-2][0-9]:[0-5][0-9]'
            AND depart GLOB '[0-2][0-9]:[0-5][0-9]'
            AND arrivee < depart AND depart < '24:00'
        )
    )
);
