
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

# Load environment variables from backend/.env
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# Read configuration
API_KEY = os.getenv("HINDSIGHT_API_KEY")
BASE_URL = os.getenv("HINDSIGHT_BASE_URL")
BANK_ID = os.getenv("HINDSIGHT_BANK_ID")

# Validate configuration
if not API_KEY or not BASE_URL or not BANK_ID:
    raise ValueError(
        "Missing Hindsight configuration. Check backend/.env"
    )

# Connect to Hindsight Cloud
client = Hindsight(
    base_url=BASE_URL,
    api_key=API_KEY
)


# STEP 1: STORE BUSINESS EXPERIENCES
def store_experience(content):
    if not content or not content.strip():
        raise ValueError("Experience cannot be empty")

    client.retain(
        bank_id=BANK_ID,
        content=content
    )

    print("Experience stored successfully!")


# STEP 2: RETRIEVE BUSINESS MEMORIES
def retrieve_memories(query):
    result = client.recall(
        bank_id=BANK_ID,
        query=query
    )

    return [
        memory.text
        for memory in result.results
    ]


# STEP 3: STORE DECISIONS AND THEIR OUTCOMES
def store_decision_experience(
    decision,
    objective,
    outcome,
    lesson,
    source="Business record"
):
    content = f"""
Decision: {decision}

Objective: {objective}

Actual outcome: {outcome}

Lesson: {lesson}

Source: {source}
"""

    store_experience(content)


# Run this file directly for a basic test
if __name__ == "__main__":

    store_experience(
        "ABC Store frequently runs out of rice during weekends."
    )

    memories = retrieve_memories(
        "Which product frequently runs out?"
    )

    print("\nRetrieved memories:")

    for memory in memories:
        print("-", memory)
