from fastapi.testclient import TestClient

from app import api, followup
from app.llm import QuotaError
from app.schemas import Answer, Turn

HISTORY = [Turn(question="What is ReLU?", answer="It is max(0, a) [1]. It trains faster than sigmoid [2].")]


def test_first_question_makes_no_model_call(monkeypatch):
    monkeypatch.setattr(followup, "generate", lambda s, p: 1 / 0)
    assert followup.standalone("What is ReLU?", []) == ("What is ReLU?", 0)


def test_follow_up_is_rewritten_using_previous_answers(monkeypatch):
    seen = {}

    def fake(system, prompt):
        seen["prompt"] = prompt
        return " Why does ReLU train faster than sigmoid? ", "m", 7
    monkeypatch.setattr(followup, "generate", fake)
    assert followup.standalone("explain the second point", HISTORY) == ("Why does ReLU train faster than sigmoid?", 7)
    assert "trains faster than sigmoid" in seen["prompt"]
    assert "[2]" not in seen["prompt"]  # old citation numbers are removed


def test_falls_back_to_the_question(monkeypatch):
    def down(s, p):
        raise QuotaError("limit")
    monkeypatch.setattr(followup, "generate", down)
    assert followup.standalone("why?", HISTORY) == ("why?", 0)
    monkeypatch.setattr(followup, "generate", lambda s, p: ("  ", "m", 3))
    assert followup.standalone("why?", HISTORY) == ("why?", 3)


def test_ask_searches_with_the_rewritten_question(store, monkeypatch):
    searched = []
    monkeypatch.setattr(api, "get_store", lambda: store)
    monkeypatch.setattr(api, "standalone", lambda q, h: ("full question", 7))
    monkeypatch.setattr(api, "retrieve", lambda s, q, ids: searched.append(q) or [])
    monkeypatch.setattr(api, "answer_from_hits", lambda q, h: Answer(text="ok", tokens=5))
    r = TestClient(api.app).post("/ask", json={
        "question": "why?", "video_ids": ["v"], "history": [{"question": "a", "answer": "b"}]})
    assert r.status_code == 200 and searched == ["full question"] and r.json()["tokens"] == 12
