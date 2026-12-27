"""Load and check the hand-labelled questions.

One JSON object per line. Times are what the player shows ("2:05") or seconds.
  {"question": "...", "video_id": "...", "start": "2:00", "end": "3:00", "type": "english"}
  {"question": "...", "type": "unanswerable"}
  {"question": "...", "video_id": "...", "type": "overview"}
A "followup" row also needs "history": [{"question": "...", "answer": "..."}].

Run `python -m eval.testset` to check the file and get a link to each labelled moment.
"""
import json
import sys

TYPES = ("english", "hindi", "comparison", "followup", "unanswerable", "overview")
DEFAULT = "eval/testset.jsonl"


def seconds(value):
    if value is None or isinstance(value, (int, float)):
        return value
    total = 0
    for part in value.split(":"):
        total = total * 60 + int(part)
    return total


def _row(line):
    row = json.loads(line)
    kind = row.get("type")
    if kind not in TYPES:
        raise ValueError(f"type must be one of {', '.join(TYPES)}")
    if not row.get("question"):
        raise ValueError("question is missing")
    row["video_id"] = row.get("video_id")
    row["start"], row["end"] = seconds(row.get("start")), seconds(row.get("end"))
    if kind == "overview" and not row["video_id"]:
        raise ValueError("overview needs a video_id")
    if kind not in ("overview", "unanswerable"):
        if not row["video_id"] or row["start"] is None or row["end"] is None:
            raise ValueError("needs video_id, start and end")
        if row["end"] <= row["start"]:
            raise ValueError("end must be after start")
    if kind == "followup" and not row.get("history"):
        raise ValueError("followup needs history")
    return row


def load(path=DEFAULT):
    rows = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.strip():
                try:
                    rows.append(_row(line))
                except ValueError as e:
                    raise ValueError(f"{path} line {number}: {e}") from e
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rows = load(*sys.argv[1:])
    for r in rows:
        link = f"https://youtu.be/{r['video_id']}?t={int(r['start'])}" if r["start"] is not None else ""
        print(f"{r['type']:<13}{r['question']}  {link}")
    print({k: sum(r["type"] == k for r in rows) for k in TYPES}, "total", len(rows))
