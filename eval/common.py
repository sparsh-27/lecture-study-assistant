"""Shared by the two evaluation scripts."""
import json
import logging
import time
from pathlib import Path

from app.followup import standalone
from app.indexing import index_video
from app.schemas import Turn
from app.transcripts import fetch_transcript

RUNS = Path("eval/runs")
logging.disable(logging.INFO)  # keep the request log out of the results


def course_videos(store, rows):
    """Index any missing video and return all of them: a question searches the whole course."""
    video_ids = sorted({r["video_id"] for r in rows if r["video_id"]})
    for v in video_ids:
        if not store.has_video(v):
            index_video(store, v, *fetch_transcript(v))
    return video_ids


def rewrite_followups(rows):
    """Rewrite once and save it, so every retrieval mode searches with the same words."""
    path = RUNS / "rewrites.json"
    saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for r in rows:
        r["query"] = r["question"]
        if r.get("history"):
            key = json.dumps([r["question"], r["history"]], ensure_ascii=False)
            if key not in saved:
                saved[key] = standalone(r["question"], [Turn(**t) for t in r["history"]])[0]
                time.sleep(4)
            r["query"] = saved[key]
    RUNS.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
