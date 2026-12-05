import pytest
from fastapi.testclient import TestClient

from app import main
from app.index_builder import POLICY_DIR
from app.retriever import Retriever
from cases import CASES

retriever = Retriever()


@pytest.mark.parametrize(
    "question,expected,kind",
    CASES,
    ids=[f"{kind}-{i + 1}" for i, (_, _, kind) in enumerate(CASES)],
)
def test_retrieval(question, expected, kind):
    result = retriever.search(question)
    if expected is None:
        assert result["answer_found"] is False
    else:
        assert result["answer_found"] is True
        assert result["results"][0]["doc_file"] == expected


def test_every_answer_has_a_source():
    result = retriever.search("How many sick days can I take?")
    assert result["answer_found"] is True
    for r in result["results"]:
        for field in ("id", "doc_title", "section", "text", "score"):
            assert r[field] not in ("", None)


def test_returned_text_is_exact_policy_text():
    result = retriever.search("When are lesson plans due?")
    top = result["results"][0]
    file_text = " ".join((POLICY_DIR / top["doc_file"]).read_text(encoding="utf-8").split())
    assert top["text"] in file_text


def test_health_endpoint():
    client = TestClient(main.app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["passages"] > 0


def test_search_endpoint_returns_cited_answer():
    client = TestClient(main.app)
    data = client.post("/search", json={"question": "How many sick days can I take?"}).json()
    assert data["answer_found"] is True
    assert data["results"][0]["doc_file"] == "sick-leave.md"


def test_unanswered_question_is_logged(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "LOG_FILE", tmp_path / "unresolved.jsonl")
    client = TestClient(main.app)
    data = client.post("/search", json={"question": "What is on the canteen menu?"}).json()
    assert data["answer_found"] is False
    log = client.get("/unresolved").json()
    assert log["count"] == 1
    assert log["items"][0]["question"] == "What is on the canteen menu?"


def test_empty_question_is_not_logged(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "LOG_FILE", tmp_path / "unresolved.jsonl")
    client = TestClient(main.app)
    data = client.post("/search", json={"question": ""}).json()
    assert data["reason"] == "empty"
    assert client.get("/unresolved").json()["count"] == 0


def test_flag_endpoint_logs_user_feedback(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "LOG_FILE", tmp_path / "unresolved.jsonl")
    client = TestClient(main.app)
    client.post("/flag", json={"question": "How many sick days?", "note": "sick-leave-03"})
    items = client.get("/unresolved").json()["items"]
    assert items[0]["reason"] == "user_flagged"