from app import answering
from app.schemas import Chunk, Hit

HITS = [Hit(chunk=Chunk(video_id="v", index=0, text="loss goes down", start=5, end=9), score=1)]


def test_citations(monkeypatch):
    monkeypatch.setattr(answering, "generate", lambda s, p: ("It falls [1]. Also [7].", "m", 5))
    a = answering.answer_from_hits("q", HITS)
    assert a.covered and [c.n for c in a.citations] == [1]


def test_not_covered(monkeypatch):
    monkeypatch.setattr(answering, "generate", lambda s, p: ("NOT_COVERED", "m", 5))
    a = answering.answer_from_hits("q", HITS)
    assert not a.covered and a.citations == []


def test_no_hits_uses_no_model():
    assert not answering.answer_from_hits("q", []).covered


def test_grouped_citations(monkeypatch):
    hits = [Hit(chunk=Chunk(video_id="v", index=i, text="t", start=i, end=i + 1), score=1) for i in range(3)]
    monkeypatch.setattr(answering, "generate", lambda s, p: ("Yes [1, 3]. Also [2,3].", "m", 5))
    assert [c.n for c in answering.answer_from_hits("q", hits).citations] == [1, 2, 3]
