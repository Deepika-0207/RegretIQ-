"""Long-term memory for RegretLab, backed by Hindsight.

main.py only calls retrieve_memories() and store_experience(), so this
file is the one place that knows where decision outcomes are kept.

Run a Hindsight server first (see https://github.com/vectorize-io/hindsight),
then optionally set:
    HINDSIGHT_URL      default http://localhost:8888
    HINDSIGHT_BANK_ID  default regretlab-decisions
"""

import os
from datetime import datetime, timezone

from hindsight_client import Hindsight

HINDSIGHT_URL = os.getenv("HINDSIGHT_URL", "http://localhost:8888")
BANK_ID = os.getenv("HINDSIGHT_BANK_ID", "regretlab-decisions")

client = Hindsight(base_url=HINDSIGHT_URL)


# Function 1: Retrieve previous memories
def retrieve_memories(query):
    """Return past experiences relevant to a proposed decision, as text.

    ai_analysis.py expects "a list of text strings", which is what
    Hindsight's recall results already are.
    """
    response = client.recall(
        bank_id=BANK_ID,
        query=str(query),
        budget="mid",
        max_tokens=2048,
    )
    return [result.text for result in response.results]


# Function 2: Store new experience
def store_experience(experience):
    """Retain what actually happened after a decision was made."""
    decision = experience["decision"]

    content = (
        f"Business decision: {decision['decision']}\n"
        f"Context at the time: {decision.get('context') or 'not recorded'}\n"
        f"Actual outcome: {experience['actual_outcome']}\n"
        f"Notes: {experience.get('notes') or 'none'}"
    )

    client.retain(
        bank_id=BANK_ID,
        content=content,
        context="Recorded real-world outcome of a past business decision",
        timestamp=datetime.now(timezone.utc),
        document_id=f"decision-{experience['decision_id']}",
        metadata={"decision_id": str(experience["decision_id"])},
    )

    return {
        "success": True,
        "message": "Experience retained in Hindsight"
    }


# Function 3: Get all memories (kept so existing imports still work)
def get_all_memories(limit=100):
    response = client.list_memories(bank_id=BANK_ID, limit=limit)
    return [item.text for item in response.items]
