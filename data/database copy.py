import sqlite3

# Connect to SQLite database
def get_connection():
    conn = sqlite3.connect("regret_lab.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Decisions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            decision_text TEXT NOT NULL,
            context TEXT,
            expected_outcome TEXT,
            decision_date TEXT
        )
    """)

    # Outcomes table
    cursor.execute("""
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

    conn.commit()
    conn.close()

    print("Database and tables created successfully!")


if __name__ == "__main__":
    create_tables()
# FUNCTION 1: Add a new business decision
def add_decision(decision_text, context, expected_outcome, decision_date):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO decisions
        (decision_text, context, expected_outcome, decision_date)
        VALUES (?, ?, ?, ?)
    """, (decision_text, context, expected_outcome, decision_date))

    decision_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return decision_id


# FUNCTION 2: Get one decision
def get_decision(decision_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM decisions WHERE id = ?",
        (decision_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result


# FUNCTION 3: Get all decisions
def get_all_decisions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM decisions")

    results = cursor.fetchall()
    conn.close()

    return results


# FUNCTION 4: Add an actual outcome
def add_outcome(decision_id, actual_outcome, outcome_date,
                regret_score, notes):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO outcomes
        (decision_id, actual_outcome, outcome_date, regret_score, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (decision_id, actual_outcome, outcome_date,
          regret_score, notes))

    outcome_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return outcome_id


# FUNCTION 5: Get outcomes for one decision
def get_outcomes_for_decision(decision_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM outcomes WHERE decision_id = ?",
        (decision_id,)
    )

    results = cursor.fetchall()
    conn.close()

    return results


# FUNCTION 6: Get all outcomes
def get_all_outcomes():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM outcomes")

    results = cursor.fetchall()
    conn.close()

    return results
# COMPATIBILITY FUNCTIONS FOR MAIN.PY

def save_decision(decision_text, context, expected_outcome, decision_date):
    return add_decision(
        decision_text,
        context,
        expected_outcome,
        decision_date
    )


def get_decisions():
    return get_all_decisions()


def save_outcome(decision_id, actual_outcome, outcome_date,
                 regret_score, notes):
    return add_outcome(
        decision_id,
        actual_outcome,
        outcome_date,
        regret_score,
        notes
    )