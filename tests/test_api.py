from unittest import mock

from tests.conftest import GOOD_ANALYSIS

import backend.main as m


def test_health(client):
    assert client.get("/health").json()["status"] == "running"


def test_blank_decision_rejected(client):
    assert client.post("/decisions", json={"decision": "   "}).status_code == 422


def test_save_and_list(client):
    r = client.post("/decisions", json={"decision": "Raise prices", "context": "c"})
    assert r.status_code == 200
    did = r.json()["data"]["id"]

    decisions = client.get("/decisions").json()["decisions"]
    assert decisions[0]["id"] == did
    assert decisions[0]["status"] == "Pending Outcome"


def test_analyze_saves_analysis_and_marks_analysed(client):
    did = client.post("/decisions", json={"decision": "X"}).json()["data"]["id"]

    with mock.patch.object(m, "retrieve_memories", return_value=["memory one"]), \
         mock.patch.object(m, "analyze_decision", return_value=GOOD_ANALYSIS):
        r = client.post("/analyze", json={"decision": "X", "decision_id": did})

    assert r.status_code == 200
    assert r.json()["memories_used"] == ["memory one"]
    assert r.json()["memory_warning"] is None

    d = client.get("/decisions").json()["decisions"][0]
    assert d["status"] == "Analysed"
    assert d["risks"] == ["Slower support", "Customer churn"]


def test_analyze_survives_hindsight_outage(client):
    with mock.patch.object(m, "retrieve_memories", side_effect=Exception("down")), \
         mock.patch.object(m, "analyze_decision", return_value=GOOD_ANALYSIS) as ai:
        r = client.post("/analyze", json={"decision": "X"})

    assert r.status_code == 200
    assert "down" in r.json()["memory_warning"]
    assert ai.call_args.args[1] == []  # AI was told there is no history


def test_analyze_reports_ai_failure_as_502(client):
    from backend.ai_analysis import AnalysisError

    with mock.patch.object(m, "retrieve_memories", return_value=[]), \
         mock.patch.object(m, "analyze_decision", side_effect=AnalysisError("boom")):
        r = client.post("/analyze", json={"decision": "X"})

    assert r.status_code == 502
    assert "boom" in r.json()["detail"]


def test_outcome_flow(client):
    did = client.post("/decisions", json={"decision": "X"}).json()["data"]["id"]

    with mock.patch.object(m, "store_experience") as store:
        r = client.post("/outcomes", json={
            "decision_id": did,
            "actual_outcome": "It worked",
            "lessons_learned": "Go slower",
            "regret_score": 3,
        })

    assert r.status_code == 200 and r.json()["memory_saved"] is True
    assert "Regret score: 3.0/10" in store.call_args.args[0]

    d = client.get("/decisions").json()["decisions"][0]
    assert d["status"] == "Completed"
    assert d["regret_score"] == 3
    assert d["lessons_learned"] == "Go slower"


def test_outcome_saved_even_if_hindsight_down(client):
    did = client.post("/decisions", json={"decision": "X"}).json()["data"]["id"]

    with mock.patch.object(m, "store_experience", side_effect=Exception("hs down")):
        r = client.post("/outcomes", json={"decision_id": did, "actual_outcome": "ok"})

    assert r.status_code == 200
    assert r.json()["memory_saved"] is False


def test_outcome_validation(client):
    assert client.post("/outcomes", json={"decision_id": 999, "actual_outcome": "x"}).status_code == 404

    did = client.post("/decisions", json={"decision": "X"}).json()["data"]["id"]
    assert client.post("/outcomes", json={"decision_id": did, "actual_outcome": "  "}).status_code == 400
    assert client.post("/outcomes", json={"decision_id": did, "actual_outcome": "x", "regret_score": 11}).status_code == 422


def test_cors_allows_any_localhost_port(client):
    for origin in ("http://localhost:5500", "http://127.0.0.1:8080", "http://localhost:3000"):
        r = client.options("/decisions", headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        })
        assert r.headers.get("access-control-allow-origin") == origin

    r = client.options("/decisions", headers={
        "Origin": "https://evil.example",
        "Access-Control-Request-Method": "POST",
    })
    assert "access-control-allow-origin" not in r.headers


def test_frontend_is_served(client):
    assert client.get("/app/").status_code == 200
    assert "RegretLab" in client.get("/app/index.html").text
