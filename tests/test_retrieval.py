from app import retrieval
from app.indexing import index_video
from app.schemas import Segment
from tests.conftest import fake_vec


def test_modes(store, monkeypatch):
    monkeypatch.setattr(retrieval, "embed_query", fake_vec)
    monkeypatch.setattr(retrieval, "_rerank", lambda q, hits: hits[::-1])
    for i, text in enumerate(["gradient descent", "cell biology"]):
        index_video(store, f"video00000{i}", [Segment(text=text, start=0, end=5)], "en")
    ids = ["video000000", "video000001"]
    hybrid = retrieval.retrieve(store, "gradient descent", ids, "hybrid")
    reranked = retrieval.retrieve(store, "gradient descent", ids, "rerank")
    assert hybrid[0].chunk.video_id == "video000000"
    assert reranked[0].chunk.video_id == "video000001"
