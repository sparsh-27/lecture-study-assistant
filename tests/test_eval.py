import json

import pytest

from app.schemas import Chunk, Citation, Hit
from eval.metrics import first_hit_rank, score, summarise_answers
from eval.testset import load, seconds


def hit(start, end):
    return Hit(chunk=Chunk(video_id="v", index=0, text="t", start=start, end=end), score=1)


def test_rank_and_score():
    assert first_hit_rank([hit(0, 10), hit(50, 60)], "v", 55, 58) == 2
    assert first_hit_rank([hit(0, 10)], "v", 20, 30) is None
    assert score([1, 2, None]) == {"hit@5": 2 / 3, "mrr": 0.5, "questions": 3}


def test_times_can_be_written_as_the_player_shows_them():
    assert [seconds(x) for x in ("2:05", "1:02:03", 90, None)] == [125, 3723, 90, None]


def _write(tmp_path, *rows):
    path = tmp_path / "set.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    return path


def test_load_reads_rows(tmp_path):
    path = _write(tmp_path,
                  {"question": "q", "video_id": "v", "start": "1:00", "end": "1:30", "type": "english"},
                  {"question": "u", "type": "unanswerable"})
    rows = load(path)
    assert rows[0]["start"] == 60 and rows[1]["video_id"] is None


@pytest.mark.parametrize("row", [
    {"question": "q", "video_id": "v", "type": "english"},  # no time range
    {"question": "q", "video_id": "v", "start": "2:00", "end": "1:00", "type": "english"},
    {"question": "q", "type": "typo"},
    {"question": "q", "type": "overview"},  # which video?
    {"question": "q", "video_id": "v", "start": 1, "end": 2, "type": "followup"},  # no history
])
def test_load_rejects_bad_labels(tmp_path, row):
    with pytest.raises(ValueError, match="line 1"):
        load(_write(tmp_path, row))


def test_answer_summary():
    cite = Citation(n=1, video_id="v", start=50, end=60, quote="x").model_dump()
    base = {"covered": True, "overview": False, "citations": [], "faithful": None, "seconds": 2.0,
            "start": None}
    records = [
        base | {"type": "english", "video_id": "v", "start": 55, "end": 58,
                "citations": [cite], "faithful": True},
        base | {"type": "hindi", "video_id": "v", "start": 500, "end": 520,
                "covered": False, "seconds": 4.0},
        base | {"type": "unanswerable", "video_id": None, "covered": False},
        base | {"type": "overview", "video_id": "v", "overview": True, "faithful": False,
                "seconds": 9.0},
    ]
    assert summarise_answers(records) == {
        "false_refusal_rate": 0.5,
        "cites_labelled_range": 0.5,
        "correct_refusal_rate": 1.0,
        "overview_routing": 1.0,
        "faithfulness": 0.5,
        "median_s": 3.0,
        "questions": 4,
    }
