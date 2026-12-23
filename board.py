import sqlite3
from pathlib import Path


def connect(save):
    target = Path(__file__).with_name("campus.db") if save else ":memory:"
    db = sqlite3.connect(target, check_same_thread=False)
    db.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL CHECK (kind IN ('Lost', 'Found')),
            item TEXT NOT NULL CHECK (length(trim(item)) BETWEEN 1 AND 60),
            place TEXT NOT NULL,
            resolved INTEGER NOT NULL DEFAULT 0 CHECK (resolved IN (0, 1))
        )
    """)
    db.commit()
    return db


def add(db, kind, item, place):
    with db:
        db.execute(
            "INSERT INTO reports (kind, item, place) VALUES (?, ?, ?)",
            (kind, item.strip(), place),
        )


def search(db, term, kind, resolved):
    return db.execute("""
        SELECT id, kind, item, place FROM reports
        WHERE resolved = ?
          AND (? = 'All' OR kind = ?)
          AND instr(lower(item), lower(?)) > 0
        ORDER BY id DESC
    """, (resolved, kind, kind, term.strip())).fetchall()


def set_status(db, report_id, resolved):
    with db:
        db.execute("UPDATE reports SET resolved = ? WHERE id = ?",
                   (resolved, report_id))


def remove(db, report_id):
    with db:
        db.execute("DELETE FROM reports WHERE id = ? AND resolved = 1",
                   (report_id,))
