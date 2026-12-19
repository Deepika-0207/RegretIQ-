import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """API client backed by a throw-away database (never touches data/regret_lab.db)."""
    monkeypatch.setenv("REGRETLAB_DB", str(tmp_path / "test.db"))

    from fastapi.testclient import TestClient

    from backend import database, main

    database.create_table()
    return TestClient(main.app)


GOOD_ANALYSIS = {
    "historical_evidence": ["Past support cut raised resolution time"],
    "missing_information": ["Current ticket volume"],
    "similarities_and_differences": ["Similar goal, different scale"],
    "risks": ["Slower support", "Customer churn"],
    "scenarios": [
        {"name": "Aggressive approach", "description": "d", "possible_outcome": "o"},
        {"name": "Balanced approach", "description": "d", "possible_outcome": "o"},
        {"name": "Alternative approach", "description": "d", "possible_outcome": "o"},
    ],
    "recommendation": "Proceed cautiously.",
    "assumptions": ["Volume is stable"],
    "confidence_level": "Medium",
    "confidence_reason": "Some relevant history.",
    "limitations": ["Small sample"],
}
