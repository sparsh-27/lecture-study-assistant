"""Scores for the evaluation. Pure functions, so they can be tested without any service."""
from statistics import median


def _overlaps(video_id, start, end, c_video, c_start, c_end):
    return c_video == video_id and c_start is not None and c_start < end and c_end > start


def first_hit_rank(hits, video_id, start, end):
    for rank, h in enumerate(hits, 1):
        c = h.chunk
        if _overlaps(video_id, start, end, c.video_id, c.start, c.end):
            return rank
    return None


def score(ranks):
    n = len(ranks)
    return {"hit@5": sum(r is not None for r in ranks) / n,
            "mrr": sum(1 / r for r in ranks if r) / n,
            "questions": n}


def _share(flags):
    """Fraction that are true, or None when there is nothing to measure."""
    flags = list(flags)
    return sum(flags) / len(flags) if flags else None


def summarise_answers(records):
    located = [r for r in records if r["start"] is not None]
    return {
        "false_refusal_rate": _share(not r["covered"] for r in located),
        "cites_labelled_range": _share(
            any(_overlaps(r["video_id"], r["start"], r["end"], c["video_id"], c["start"], c["end"])
                for c in r["citations"]) for r in located),
        "correct_refusal_rate": _share(
            not r["covered"] for r in records if r["type"] == "unanswerable"),
        "overview_routing": _share(
            r["overview"] == (r["type"] == "overview") for r in records),
        "faithfulness": _share(r["faithful"] for r in records if r["faithful"] is not None),
        "median_s": median(r["seconds"] for r in records),
        "questions": len(records),
    }
