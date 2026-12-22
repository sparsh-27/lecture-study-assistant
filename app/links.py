import re
from urllib.parse import parse_qs, urlparse

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


def parse_link(url: str) -> tuple[str, str]:
    u = urlparse(url.strip())
    if u.hostname not in HOSTS:
        raise ValueError("Paste a YouTube video or playlist link.")
    q = parse_qs(u.query)
    parts = [p for p in u.path.split("/") if p]
    if u.hostname == "youtu.be" and parts:
        vid = parts[0]
    elif "v" in q:
        vid = q["v"][0]
    elif len(parts) == 2 and parts[0] in {"shorts", "live", "embed"}:
        vid = parts[1]
    elif "list" in q:
        return "playlist", q["list"][0]
    else:
        raise ValueError("No video or playlist found in this link.")
    if not VIDEO_ID.match(vid):
        raise ValueError("That video ID is not valid.")
    return "video", vid
