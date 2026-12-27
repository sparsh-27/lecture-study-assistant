"""Protections needed once strangers can use the app."""
from fastapi.testclient import TestClient

from app import api
from app.limits import DailyLimiter
from app.transcripts import TranscriptError


def _client(store, monkeypatch):
    monkeypatch.setattr(api, "get_store", lambda: store)
    monkeypatch.setattr(api, "ask_limit", DailyLimiter(2))
    monkeypatch.setattr(api, "ask_total", DailyLimiter(3))
    monkeypatch.setattr(api, "index_limit", DailyLimiter(10))
    monkeypatch.setattr(api, "new_video_total", DailyLimiter(10))
    monkeypatch.setattr(api, "answer", lambda s, b: __import__("app.schemas").schemas.Answer(text="a"))
    return TestClient(api.app)


def _ask(client, forwarded):
    return client.post("/ask", json={"question": "q", "video_ids": ["v"]},
                       headers={"x-forwarded-for": forwarded}).status_code


def test_faking_the_address_does_not_reset_the_limit(store, monkeypatch):
    client = _client(store, monkeypatch)
    monkeypatch.setattr(api.settings, "trusted_proxies", 0)
    assert [_ask(client, ip) for ip in ("1.1.1.1", "2.2.2.2", "3.3.3.3")] == [200, 200, 429]


def test_behind_a_proxy_the_address_it_added_is_used(store, monkeypatch):
    client = _client(store, monkeypatch)
    monkeypatch.setattr(api.settings, "trusted_proxies", 1)
    codes = [_ask(client, f"{fake}, 9.9.9.9") for fake in ("1.1.1.1", "2.2.2.2", "3.3.3.3")]
    assert codes == [200, 200, 429]


def test_all_visitors_together_are_capped(store, monkeypatch):
    client = _client(store, monkeypatch)
    monkeypatch.setattr(api.settings, "trusted_proxies", 1)
    assert [_ask(client, f"8.8.8.{i}") for i in range(4)] == [200, 200, 200, 429]


def _job(client, url, pasted=None):
    job_id = client.post("/index", json={"url": url, "pasted": pasted}).json()["job_id"]
    return client.get(f"/jobs/{job_id}").json()


def test_playlist_failure_says_why(store, monkeypatch):
    client = _client(store, monkeypatch)

    def boom(*a):
        raise TranscriptError("The transcript service failed.")

    monkeypatch.setattr(api, "playlist_video_ids", boom)
    job = _job(client, "https://youtube.com/playlist?list=PLx")
    assert job["status"] == "failed" and job["errors"] == ["The transcript service failed."]


def test_new_videos_are_capped_per_day(store, monkeypatch):
    client = _client(store, monkeypatch)
    monkeypatch.setattr(api, "new_video_total", DailyLimiter(1))
    url = "https://youtu.be/dQw4w9WgXcQ"
    assert _job(client, url, "0:01 hello")["status"] == "done"
    job = _job(client, url, "0:01 hello")
    assert job["status"] == "failed" and "tomorrow" in job["errors"][0]


def test_reranker_scores_a_few_passages_at_a_time(monkeypatch):
    from app import retrieval
    from app.schemas import Chunk, Hit

    sizes = []

    class Fake:
        def rerank(self, request):
            sizes.append(len(request.passages))
            return [{"id": p["id"], "score": float(p["text"])} for p in request.passages]

    monkeypatch.setattr(retrieval, "_ranker", lambda: Fake())
    hits = [Hit(chunk=Chunk(video_id="v", index=i, text=str(i % 7)), score=0) for i in range(20)]
    ranked = retrieval._rerank("q", hits)
    assert max(sizes) <= 2 and sum(sizes) == 20
    assert [h.score for h in ranked] == sorted((h.score for h in ranked), reverse=True)
    assert all(h.chunk.text == str(int(h.score)) for h in ranked)


def test_reranker_runs_on_one_thread(monkeypatch, tmp_path):
    from app import retrieval

    made = []

    class Fake:
        def __init__(self, **kwargs):
            self.model_dir = tmp_path

    monkeypatch.setattr(retrieval, "Ranker", Fake)
    monkeypatch.setattr(retrieval.ort, "InferenceSession", lambda path, sess_options: made.append(sess_options))
    retrieval._ranker.cache_clear()
    try:
        retrieval._ranker()
    finally:
        retrieval._ranker.cache_clear()
    assert made[0].intra_op_num_threads == 1
