from fastapi.testclient import TestClient

from app import api
from app.limits import DailyLimiter


def test_limiter():
    lim = DailyLimiter(2)
    assert [lim.allow("a") for _ in range(3)] == [True, True, False]
    assert lim.allow("b")


def test_paste_then_job_done(store, monkeypatch):
    monkeypatch.setattr(api, "get_store", lambda: store)
    c = TestClient(api.app)
    r = c.post("/index", json={"url": "https://youtu.be/dQw4w9WgXcQ", "pasted": "0:01 hello\n0:09 bye"})
    job = c.get(f"/jobs/{r.json()['job_id']}").json()
    assert job["status"] == "done" and job["video_ids"][0].endswith("dQw4w9WgXcQ")


def test_bad_link(store, monkeypatch):
    monkeypatch.setattr(api, "get_store", lambda: store)
    assert TestClient(api.app).post("/index", json={"url": "https://x.com"}).status_code == 400
