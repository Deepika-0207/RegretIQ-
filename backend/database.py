
import sqlite3
import json
from pathlib import Path
from datetime import date
from contextlib import contextmanager

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "regret_lab.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_text TEXT NOT NULL,
                context TEXT,
                expected_outcome TEXT,
                decision_date TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS outcomes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_id INTEGER NOT NULL,
                actual_outcome TEXT NOT NULL,
                outcome_date TEXT,
                regret_score REAL,
                notes TEXT,
                FOREIGN KEY (decision_id)
                    REFERENCES decisions(id)
            )
        """)

        decision_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(decisions)"
            ).fetchall()
        }

        if "options" not in decision_columns:
            conn.execute(
                "ALTER TABLE decisions ADD COLUMN options TEXT"
            )

        outcome_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(outcomes)"
            ).fetchall()
        }

        new_columns = {
            "actual_action": "TEXT",
            "went_well": "TEXT",
            "went_wrong": "TEXT",
            "lessons_learned": "TEXT"
        }

        for column, data_type in new_columns.items():
            if column not in outcome_columns:
                conn.execute(
                    f"ALTER TABLE outcomes ADD COLUMN {column} {data_type}"
                )


def format_decision(row):
    if row is None:
        return None

    item = dict(row)

    item["decision"] = item["decision_text"]
    item["title"] = item["decision_text"]
    item["date"] = item["decision_date"]
    item["outcome"] = item.get("actual_outcome") or ""

    item["status"] = (
        "Completed" if item["outcome"] else "Pending Outcome"
    )

    try:
        item["options"] = json.loads(item.get("options") or "[]")
    except (ValueError, TypeError):
        item["options"] = []

    return item


def save_decision(data):
    decision_text = data.get("decision")

    if not decision_text:
        raise ValueError("Decision text is required")

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO decisions (
                decision_text,
                context,
                expected_outcome,
                decision_date,
                options
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            decision_text,
            data.get("context"),
            data.get("expected_outcome"),
            date.today().isoformat(),
            json.dumps(data.get("options") or [])
        ))

        decision_id = cursor.lastrowid

    return {"id": decision_id}


def get_decisions():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                d.*,
                o.actual_action,
                o.actual_outcome,
                o.regret_score,
                o.notes,
                o.went_well,
                o.went_wrong,
                o.lessons_learned
            FROM decisions d
            LEFT JOIN outcomes o
                ON o.id = (
                    SELECT MAX(o2.id)
                    FROM outcomes o2
                    WHERE o2.decision_id = d.id
                )
            ORDER BY d.id DESC
        """).fetchall()

    return [format_decision(row) for row in rows]


def get_decision(decision_id):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                d.*,
                o.actual_action,
                o.actual_outcome,
                o.regret_score,
                o.notes,
                o.went_well,
                o.went_wrong,
                o.lessons_learned
            FROM decisions d
            LEFT JOIN outcomes o
                ON o.id = (
                    SELECT MAX(o2.id)
                    FROM outcomes o2
                    WHERE o2.decision_id = d.id
                )
            WHERE d.id = ?
        """, (decision_id,)).fetchone()

    return format_decision(row)


def save_outcome(data):
    actual_outcome = (
        data.get("actual_outcome")
        or data.get("outcome")
    )

    if not actual_outcome:
        raise ValueError("Actual outcome is required")

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO outcomes (
                decision_id,
                actual_action,
                actual_outcome,
                outcome_date,
                regret_score,
                notes,
                went_well,
                went_wrong,
                lessons_learned
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["decision_id"],
            data.get("actual_action"),
            actual_outcome,
            date.today().isoformat(),
            data.get("regret_score"),
            data.get("notes"),
            data.get("went_well"),
            data.get("went_wrong"),
            data.get("lessons_learned")
        ))

        outcome_id = cursor.lastrowid

    return {"id": outcome_id}


create_table()
