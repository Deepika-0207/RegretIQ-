import logging
import os

from backend import settings  # noqa: F401  (loads .env)

logger = logging.getLogger(__name__)

_client = None


class MemoryUnavailable(RuntimeError):
    """Raised when Hindsight is not configured or cannot be reached."""


def _get_settings():
    api_key = os.getenv("HINDSIGHT_API_KEY")
    base_url = os.getenv("HINDSIGHT_BASE_URL")
    bank_id = os.getenv("HINDSIGHT_BANK_ID")

    missing = [
        name
        for name, value in (
            ("HINDSIGHT_API_KEY", api_key),
            ("HINDSIGHT_BASE_URL", base_url),
            ("HINDSIGHT_BANK_ID", bank_id),
        )
        if not value
    ]
    if missing:
        raise MemoryUnavailable(
            f"Hindsight is not configured (missing {', '.join(missing)}). "
            "Add them to backend/.env"
        )
    return api_key, base_url, bank_id


def _get_client():
    """Create the Hindsight client on first use, not at import time."""
    global _client
    api_key, base_url, bank_id = _get_settings()

    if _client is None:
        from hindsight_client import Hindsight

        _client = Hindsight(base_url=base_url, api_key=api_key)

    return _client, bank_id


# STEP 1: STORE BUSINESS EXPERIENCES
def store_experience(content):
    if not content or not content.strip():
        raise ValueError("Experience cannot be empty")

    client, bank_id = _get_client()

    try:
        client.retain(bank_id=bank_id, content=content)
    except Exception as error:
        raise MemoryUnavailable(f"Could not store experience: {error}") from error

    logger.info("Experience stored in Hindsight")


# STEP 2: RETRIEVE BUSINESS MEMORIES
def retrieve_memories(query, limit=12):
    client, bank_id = _get_client()

    try:
        result = client.recall(bank_id=bank_id, query=query, max_tokens=2000)
    except Exception as error:
        raise MemoryUnavailable(f"Could not recall memories: {error}") from error

    seen, unique = set(), []
    for memory in result.results or []:
        text = (memory.text or "").strip()
        key = text.split(" | ")[0].lower()  # ignore the "When/Involving" suffixes
        if text and key not in seen:
            seen.add(key)
            unique.append(text)

    return unique[:limit]

# STEP 3: STORE DECISIONS AND THEIR OUTCOMES
def store_decision_experience(
    decision, objective, outcome, lesson, source="Business record"
):
    content = f"""
Decision: {decision}

Objective: {objective}

Actual outcome: {outcome}

Lesson: {lesson}

Source: {source}
"""
    store_experience(content)
