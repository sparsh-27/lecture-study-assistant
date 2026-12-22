"""Move each citation from the start of its passage to the line that supports the claim."""
import re

STOPWORDS = set("""a an and are as at be been but by can do does for from has have how in into is it its
of on or so such that the their then there these this to used uses was we what when which will with you your""".split())
LEAD_IN = 2  # seconds of context before the matched line


def _words(text):
    return {w for w in re.findall(r"\w+", text.lower()) if w not in STOPWORDS}


def _claim(answer_text, n):
    """Words of the first sentence that cites [n]."""
    for sentence in re.split(r"(?<=[.!?।])\s+", answer_text):
        for group in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", sentence):
            if n in (int(x) for x in group.split(",")):
                return _words(re.sub(r"\[[\d,\s]*\]", " ", sentence))
    return set()


def _best_start(claim, segments):
    words = [_words(s["text"]) for s in segments]
    # words that appear in fewer lines say more about where the claim is made
    weight = {w: 1 / sum(w in line for line in words) for w in claim if any(w in line for line in words)}
    best, best_key = None, None
    for i, segment in enumerate(segments):
        own = claim & words[i]
        pair = own | (claim & words[i + 1] if i + 1 < len(words) else set())
        if not own or len(pair) < 2:  # one shared word is too weak to move on
            continue
        key = (sum(weight[w] for w in pair), sum(weight[w] for w in own))
        if best_key is None or key > best_key:
            best, best_key = segment["start"], key
    return best


def pinpoint(answer, store):
    for c in answer.citations:
        if c.start is None:
            continue
        video = store.get_video(c.video_id)
        if not video:
            continue
        inside = [s for s in video["segments"] if s["start"] is not None and c.start <= s["start"] < c.end]
        found = _best_start(_claim(answer.text, c.n), inside)
        if found is not None:
            c.start = max(c.start, found - LEAD_IN)
    return answer
