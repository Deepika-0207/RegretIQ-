import sqlite3
import json
from pathlib import Path
from uuid import uuid4


# Database location: main project folder
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "regret_lab.db"


# Connect to SQLite database
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Create table if it does not exist
def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS hindsight_decisions (
                decision_id TEXT PRIMARY KEY,
                decision_data TEXT NOT NULL,
                outcome_data TEXT
            )
        """)
        conn.commit()


# Convert Pydantic models or dictionaries into dictionaries
def to_dict(data):
    if hasattr(data, "model_dump"):
        return data.model_dump()
    if hasattr(data, "dict"):
        return data.dict()
    if isinstance(data, dict):
        return data
    raise TypeError("Expected a dictionary or Pydantic model")


# Function 1: Save a new decision
def save_decision(decision):
    initialize_database()

    decision = to_dict(decision)

    decision_id = str(
        decision.get("decision_id") or decision.get("id") or uuid4()
    )

    decision["decision_id"] = decision_id

    with get_connection() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO hindsight_decisions
            (decision_id, decision_data, outcome_data)
            VALUES (
                ?,
                ?,
                COALESCE(
                    (SELECT outcome_data
                     FROM hindsight_decisions
                     WHERE decision_id = ?),
                    NULL
                )
            )
        """, (
            decision_id,
            json.dumps(decision, default=str),
            decision_id
        ))

        conn.commit()

    return decision


# Function 2: Retrieve all decisions
def get_decisions():
    initialize_database()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT decision_data, outcome_data
            FROM hindsight_decisions
            ORDER BY rowid DESC
        """).fetchall()

    results = []

    for row in rows:
        decision = json.loads(row["decision_data"])

        if row["outcome_data"]:
            decision["actual_outcome"] = json.loads(
                row["outcome_data"]
            )

        results.append(decision)

    return results


# Function 3: Retrieve one decision
def get_decision(decision_id):
    initialize_database()

    with get_connection() as conn:
        row = conn.execute("""
            SELECT decision_data, outcome_data
            FROM hindsight_decisions
            WHERE decision_id = ?
        """, (str(decision_id),)).fetchone()

    if row is None:
        return None

    decision = json.loads(row["decision_data"])

    if row["outcome_data"]:
        decision["actual_outcome"] = json.loads(
            row["outcome_data"]
        )

    return decision


# Function 4: Save the actual outcome
def save_outcome(outcome):
    initialize_database()

    outcome = to_dict(outcome)

    decision_id = outcome.get("decision_id")

    if not decision_id:
        raise ValueError("decision_id is required to save an outcome")

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE hindsight_decisions
            SET outcome_data = ?
            WHERE decision_id = ?
        """, (
            json.dumps(outcome, default=str),
            str(decision_id)
        ))

        conn.commit()

        if cursor.rowcount == 0:
            raise ValueError(
                f"Decision {decision_id} was not found"
            )

    return {
        "success": True,
        "message": "Outcome saved successfully",
        "decision_id": str(decision_id)
    }


# Original memory functionality
memory_store = []


# Retrieve previous memories
def retrieve_memories(query):
    results = []

    for memory in memory_store:
        if query.lower() in str(memory).lower():
            results.append(memory)

    return results


# Store new experience
def store_experience(experience):
    memory_store.append(experience)

    return {
        "success": True,
        "message": "Experience stored successfully"
    }


# Get all memories
def get_all_memories():
    return memory_store


# Initialize database when module loads
initialize_database()