"""Shared database path helper so all modules open the same rms.db."""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "rms.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def _add_column_if_missing(cur, table, column, coltype):
    cols = [r[1] for r in cur.execute(f"PRAGMA table_info({table})")]
    if column not in cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {coltype}")


def ensure_tables():
    con = get_connection()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS course (
        cid INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id TEXT,
        name TEXT,
        year TEXT,
        semester TEXT,
        subjects TEXT,
        UNIQUE(name, year, semester)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS student (
        roll INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        gender TEXT,
        dob TEXT,
        contact TEXT,
        admission TEXT,
        course TEXT,
        year TEXT,
        sem TEXT,
        state TEXT,
        city TEXT,
        pin TEXT,
        address TEXT,
        section TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS faculty (
        fid INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        contact TEXT,
        course TEXT,
        gender TEXT,
        dob TEXT,
        doj TEXT,
        address TEXT,
        salary TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS result (
        rid INTEGER PRIMARY KEY AUTOINCREMENT,
        roll TEXT,
        name TEXT,
        course TEXT,
        year TEXT,
        sem TEXT,
        exam_type TEXT,
        marks_json TEXT,
        total_marks INTEGER,
        full_marks INTEGER,
        percentage REAL,
        status TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        aid INTEGER PRIMARY KEY AUTOINCREMENT,
        roll TEXT,
        name TEXT,
        course TEXT,
        year TEXT,
        sem TEXT,
        date TEXT,
        status TEXT,
        section TEXT,
        subject TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS employee (
        eid INTEGER PRIMARY KEY AUTOINCREMENT,
        f_name TEXT,
        l_name TEXT,
        contact TEXT,
        email TEXT UNIQUE,
        question TEXT,
        answer TEXT,
        password TEXT,
        role TEXT,
        faculty_id TEXT,
        roll TEXT
    )
    """)

    for col, typ in [("role", "TEXT"), ("faculty_id", "TEXT"), ("roll", "TEXT")]:
        _add_column_if_missing(cur, "employee", col, typ)
    for col, typ in [("section", "TEXT"), ("password", "TEXT")]:
        _add_column_if_missing(cur, "student", col, typ)
    _add_column_if_missing(cur, "attendance", "section", "TEXT")
    _add_column_if_missing(cur, "attendance", "subject", "TEXT")
    _add_column_if_missing(cur, "course", "course_id", "TEXT")
    cur.execute("UPDATE employee SET role='faculty' WHERE role IS NULL OR role='' OR role='admin'")

    con.commit()
    con.close()
