from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def ask(q: str) -> dict:
    res = client.post("/api/query", json={"query": q})
    assert res.status_code == 200
    return res.json()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_python_devs_who_cleared_l1():
    body = ask("Show me all Python devs who cleared L1 screening.")
    assert body["filters"] == {"skills": ["python"], "l1_status": "passed"}
    assert body["candidate_ids"] == ["C001", "C006", "C008"]
    assert body["summary"].startswith("Found 3 candidates")


def test_react_with_experience_and_notice():
    body = ask("Find React candidates with at least 3 years experience who can join in 30 days.")
    assert body["filters"]["min_experience"] == 3
    assert body["filters"]["max_notice_days"] == 30
    assert body["candidate_ids"] == ["C002"]


def test_waiting_for_l2():
    body = ask("How many candidates are waiting for L2 simulation?")
    assert body["filters"] == {"current_stage": "L2_Simulation"}
    assert len(body["candidate_ids"]) == 3


def test_no_match_never_invents_candidates():
    body = ask("Show DevOps engineers at the offer stage")
    assert body["candidate_ids"] == []
    assert body["summary"] == "0 candidates found for that query."


def test_empty_query_rejected():
    assert client.post("/api/query", json={"query": ""}).status_code == 422
