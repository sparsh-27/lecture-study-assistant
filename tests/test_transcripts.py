import pytest

from app.links import parse_link
from app.transcripts import parse_pasted


@pytest.mark.parametrize("url,expected", [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", ("video", "dQw4w9WgXcQ")),
    ("https://youtu.be/dQw4w9WgXcQ?t=10", ("video", "dQw4w9WgXcQ")),
    ("https://youtube.com/shorts/dQw4w9WgXcQ", ("video", "dQw4w9WgXcQ")),
    ("https://www.youtube.com/playlist?list=PLabc123", ("playlist", "PLabc123")),
])
def test_parse_link(url, expected):
    assert parse_link(url) == expected


@pytest.mark.parametrize("url", ["https://example.com/watch?v=dQw4w9WgXcQ", "hello", "https://youtube.com/"])
def test_bad_link(url):
    with pytest.raises(ValueError):
        parse_link(url)


def test_pasted_with_timestamps():
    segs = parse_pasted("0:05 hello there\n1:02:03 last line")
    assert [(s.start, s.end) for s in segs] == [(5, 3723), (3723, 3723)]
    assert segs[0].text == "hello there"


def test_pasted_without_timestamps():
    segs = parse_pasted("just some text\nmore text")
    assert len(segs) == 2 and segs[0].start is None
