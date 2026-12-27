"""Retrieval before and after each upgrade: python -m eval.run [testset]"""
import sys
import time
from statistics import median

from app.retrieval import retrieve
from app.store import make_store
from eval.common import RUNS, course_videos, rewrite_followups
from eval.metrics import first_hit_rank, score
from eval.testset import DEFAULT, load

MODES = ("dense", "hybrid", "rerank")


def main(path=DEFAULT):
    rows = load(path)
    store = make_store()
    video_ids = course_videos(store, rows)
    located = [r for r in rows if r["start"] is not None]
    rewrite_followups(located)
    retrieve(store, "warm up", video_ids)  # load the reranker before timing
    lines = ["| mode | hit@5 | MRR | median seconds | questions |", "|---|---|---|---|---|"]
    for mode in MODES:
        ranks, taken = [], []
        for r in located:
            t = time.time()
            hits = retrieve(store, r["query"], video_ids, mode)
            taken.append(time.time() - t)
            ranks.append(first_hit_rank(hits, r["video_id"], r["start"], r["end"]))
            time.sleep(1)  # stay under the per-minute limit
        s = score(ranks)
        lines.append(f"| {mode} | {s['hit@5']:.2f} | {s['mrr']:.2f} | {median(taken):.2f} | {s['questions']} |")
        print(lines[-1])
    (RUNS / "retrieval.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSaved to {RUNS / 'retrieval.md'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
