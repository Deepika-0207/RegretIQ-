import sqlite3
import json

DB_NAME = "regretlab.db"


# Create the memories table if it does not exist
def create_memory_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            experience TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Function 1: Retrieve previous memories
def retrieve_memories(query):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT experience FROM memories")
    rows = cursor.fetchall()

    conn.close()

    results = []
    search_text = str(query).lower()

    for row in rows:
        memory = json.loads(row[0])

        if search_text in json.dumps(memory).lower():
            results.append(memory)

    return results


# Function 2: Store new experience
def store_experience(experience):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    memory_json = json.dumps(experience)

    cursor.execute(
        "INSERT INTO memories (experience) VALUES (?)",
        (memory_json,)
    )

    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": "Experience stored permanently"
    }


# Function 3: Get all memories
def get_all_memories():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT experience FROM memories")
    rows = cursor.fetchall()

    conn.close()

    return [json.loads(row[0]) for row in rows]


# Create the table when this file is imported
create_memory_table()
