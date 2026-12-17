import sqlite3

DB_NAME = "regretlab.db"


def create_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            decision TEXT NOT NULL,
            context TEXT,
            options TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS outcomes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            decision_id INTEGER,
            outcome TEXT NOT NULL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_decision(data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    options = str(data.get("options", []))

    cursor.execute("""
        INSERT INTO decisions (decision, context, options)
        VALUES (?, ?, ?)
    """, (
        data["decision"],
        data.get("context"),
        options
    ))

    decision_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {"id": decision_id}


def get_decisions():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM decisions")
    rows = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return rows


def get_decision(decision_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM decisions WHERE id = ?",
        (decision_id,)
    )

    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None


def save_outcome(data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO outcomes
        (decision_id, outcome, notes)
        VALUES (?, ?, ?)
    """, (
        data["decision_id"],
        data["outcome"],
        data.get("notes")
    ))

    outcome_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {"id": outcome_id}


create_table()
