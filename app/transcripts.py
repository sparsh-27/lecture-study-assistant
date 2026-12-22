import re
import time

import httpx
from youtube_transcript_api import YouTubeTranscriptApi

from app.config import settings
from app.schemas import Segment

API = "https://api.supadata.ai/v1"
STAMP = re.compile(r"^\s*\[?((?:\d+:)?\d{1,2}:\d{2})\]?\s*(.*)$")


class TranscriptError(Exception):
    pass


def parse_pasted(text: str) -> list[Segment]:
    segments: list[Segment] = []
    pending = None
    for line in text.splitlines():
        m = STAMP.match(line)
        if m:
            seconds = 0
            for part in m.group(1).split(":"):
                seconds = seconds * 60 + int(part)
            pending = seconds
            line = m.group(2)
        if line.strip():
            segments.append(Segment(text=line.strip(), start=pending))
            pending = None
    for i, s in enumerate(segments):
        if s.start is not None:
            later = [x.start for x in segments[i + 1:] if x.start is not None]
            s.end = later[0] if later else s.start
    return segments


def _local(video_id):
    try:
        t = YouTubeTranscriptApi().fetch(video_id, languages=["en", "en-IN", "hi"])
    except Exception as e:
        raise TranscriptError("Could not fetch captions. Paste the transcript instead.") from e
    return [Segment(text=s.text, start=s.start, end=s.start + s.duration) for s in t], t.language_code


def _get(path, params=None):
    r = httpx.get(f"{API}{path}", params=params,
                  headers={"x-api-key": settings.supadata_api_key}, timeout=60)
    if r.status_code == 206:
        raise TranscriptError("This video has no captions, so it is not supported.")
    if r.status_code >= 400:
        raise TranscriptError("The transcript service failed. Paste the transcript instead.")
    return r.status_code, r.json()


def _supadata(video_id):
    # mode=native: never pay credits for AI-generated transcripts
    status, data = _get("/transcript", {"url": f"https://youtu.be/{video_id}", "mode": "native"})
    if status == 202:
        job = data["jobId"]
        for _ in range(120):
            time.sleep(1)
            _, data = _get(f"/transcript/{job}")
            if data["status"] == "completed":
                break
            if data["status"] == "failed":
                raise TranscriptError("Transcript job failed. Paste the transcript instead.")
        else:
            raise TranscriptError("Transcript job timed out. Try again.")
    if not data.get("content"):
        raise TranscriptError("This video has no captions, so it is not supported.")
    segments = [Segment(text=c["text"], start=c["offset"] / 1000,
                        end=(c["offset"] + c["duration"]) / 1000) for c in data["content"]]
    return segments, data.get("lang", "en")


def fetch_transcript(video_id: str) -> tuple[list[Segment], str]:
    return _supadata(video_id) if settings.transcript_source == "supadata" else _local(video_id)


def playlist_video_ids(playlist_id: str, limit: int) -> list[str]:
    _, data = _get("/youtube/playlist/videos", {"id": playlist_id, "limit": limit})
    return data["videoIds"][:limit]
