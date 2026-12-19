import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "regret_lab.db"


def get_db_path():
    """DB location. Override with REGRETLAB_DB (used by the tests)."""
    return Path(os.getenv("REGRETLAB_DB") or DEFAULT_DB_PATH)


@contextmanager
def get_connection():
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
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


def _columns(conn, table):
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}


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
                FOREIGN KEY (decision_id) REFERENCES decisions(id)
            )
        """)

        # Migrations for databases created by earlier versions
        for column, kind in {"options": "TEXT", "analysis": "TEXT"}.items():
            if column not in _columns(conn, "decisions"):
                conn.execute(f"ALTER TABLE decisions ADD COLUMN {column} {kind}")

        for column in ("actual_action", "went_well", "went_wrong", "lessons_learned"):
            if column not in _columns(conn, "outcomes"):
                conn.execute(f"ALTER TABLE outcomes ADD COLUMN {column} TEXT")


def _load_json(value, default):
    try:
        return json.loads(value) if value else default
    except (ValueError, TypeError):
        return default


def format_decision(row):
    if row is None:
        return None

    item = dict(row)

    item["decision"] = item["decision_text"]
    item["title"] = item["decision_text"]
    item["date"] = item["decision_date"]
    item["outcome"] = item.get("actual_outcome") or ""
    item["options"] = _load_json(item.get("options"), [])

    analysis = _load_json(item.pop("analysis", None), None)
    item["analysis"] = analysis
    item["risks"] = analysis.get("risks", []) if isinstance(analysis, dict) else []

    if item["outcome"]:
        item["status"] = "Completed"
    elif analysis:
        item["status"] = "Analysed"
    else:
        item["status"] = "Pending Outcome"

    return item


_SELECT_DECISION = """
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
            SELECT MAX(o2.id) FROM outcomes o2 WHERE o2.decision_id = d.id
        )
"""


def save_decision(data):
    decision_text = (data.get("decision") or "").strip()

    if not decision_text:
        raise ValueError("Decision text is required")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO decisions (
                decision_text, context, expected_outcome, decision_date, options
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                decision_text,
                data.get("context"),
                data.get("expected_outcome"),
                date.today().isoformat(),
                json.dumps(data.get("options") or []),
            ),
        )
        decision_id = cursor.lastrowid

    return {"id": decision_id}


def save_analysis(decision_id, analysis, memories=None):
    """Store the AI analysis on the decision so the dashboard can use it."""
    payload = dict(analysis)
    if memories is not None:
        payload["memories_used"] = memories

    with get_connection() as conn:
        conn.execute(
            "UPDATE decisions SET analysis = ? WHERE id = ?",
            (json.dumps(payload), decision_id),
        )


def get_decisions():
    with get_connection() as conn:
        rows = conn.execute(_SELECT_DECISION + " ORDER BY d.id DESC").fetchall()

    return [format_decision(row) for row in rows]


def get_decision(decision_id):
    with get_connection() as conn:
        row = conn.execute(
            _SELECT_DECISION + " WHERE d.id = ?", (decision_id,)
        ).fetchone()

    return format_decision(row)


def save_outcome(data):
    actual_outcome = (data.get("actual_outcome") or data.get("outcome") or "").strip()

    if not actual_outcome:
        raise ValueError("Actual outcome is required")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO outcomes (
                decision_id, actual_action, actual_outcome, outcome_date,
                regret_score, notes, went_well, went_wrong, lessons_learned
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["decision_id"],
                data.get("actual_action"),
                actual_outcome,
                date.today().isoformat(),
                data.get("regret_score"),
                data.get("notes"),
                data.get("went_well"),
                data.get("went_wrong"),
                data.get("lessons_learned"),
            ),
        )
        outcome_id = cursor.lastrowid

    return {"id": outcome_id}


create_table()
