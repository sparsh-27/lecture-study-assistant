from app import answering, api
from app.indexing import index_video
from app.schemas import Chunk, Hit, Segment


def _hit(i, video_id="v"):
    return Hit(chunk=Chunk(video_id=video_id, index=i, text=f"part {i}", start=i * 60.0,
                           end=i * 60.0 + 60), score=1.0)


def _lecture(store, video_id, lines=200):
    segments = [Segment(text=f"line {i} " + "word " * 30, start=i * 10.0, end=i * 10.0 + 10)
                for i in range(lines)]
    index_video(store, video_id, segments, "en")


def test_model_can_flag_a_whole_lecture_question(monkeypatch):
    replies = iter([("OVERVIEW", "m", 5), ("WHOLE", "m", 2)])
    monkeypatch.setattr(answering, "generate", lambda s, p: next(replies))
    result = answering.answer_from_hits("what is this video about", [_hit(0)])
    assert result.overview and result.tokens == 7 and not result.citations


def test_spread_covers_the_whole_lecture_in_order(store):
    _lecture(store, "a")
    everything = [h.chunk.index for h in store.spread(["a"], 1000)]
    picked = [h.chunk.index for h in store.spread(["a"], 5)]
    assert everything == sorted(everything) and len(everything) > 5
    assert len(picked) == 5 and picked == sorted(picked)
    assert picked[0] == everything[0] and picked[-1] == everything[-1]


def test_spread_takes_from_every_lecture(store):
    ids = [f"v{i}" for i in range(10)]
    for v in ids:
        _lecture(store, v, lines=40)
    assert {h.chunk.video_id for h in store.spread(ids, 12)} == set(ids)


def test_ask_summarises_when_flagged(store, monkeypatch):
    _lecture(store, "a")
    replies = iter([("OVERVIEW", "m", 3), ("WHOLE", "m", 2), ("It covers lines [1].", "m", 9)])
    monkeypatch.setattr(answering, "generate", lambda s, p: next(replies))
    monkeypatch.setattr(api, "retrieve", lambda *a, **k: [_hit(0, "a")])
    result = api.answer(store, api.AskRequest(question="what is this video about", video_ids=["a"]))
    assert result.overview and result.covered and result.citations[0].start == 0 and result.tokens == 14


def test_refusal_names_one_lecture(store, monkeypatch):
    monkeypatch.setattr(answering, "generate", lambda s, p: ("NOT_COVERED", "m", 3))
    monkeypatch.setattr(api, "retrieve", lambda *a, **k: [_hit(0, "a")])
    one = api.answer(store, api.AskRequest(question="q", video_ids=["a"]))
    two = api.answer(store, api.AskRequest(question="q", video_ids=["a", "b"]))
    assert one.text == "This lecture does not cover that."
    assert two.text == "These lectures do not cover that."


def test_wrongly_flagged_specific_question_is_answered_from_search(monkeypatch):
    replies = iter([("OVERVIEW", "m", 5), ("SPECIFIC", "m", 2), ("It is a rule [1].", "m", 6)])
    prompts = []

    def fake(system, prompt):
        prompts.append((system, prompt))
        return next(replies)

    monkeypatch.setattr(answering, "generate", fake)
    result = answering.answer_from_hits("what is linearity of expectation", [_hit(0)])
    assert not result.overview and result.citations[0].n == 1 and result.tokens == 13
    assert "part 0" not in prompts[1][1]  # the check sees the question only
    assert "OVERVIEW" not in prompts[2][0]  # and the retry cannot flag it again
