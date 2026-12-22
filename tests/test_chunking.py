from app.chunking import chunk_segments
from app.schemas import Segment


def segs(n):
    return [Segment(text=f"word{i} " * 10, start=i * 10, end=i * 10 + 10) for i in range(n)]


def test_chunks_keep_times_and_overlap():
    chunks = chunk_segments("v", segs(10), max_chars=200, overlap_chars=70)
    assert len(chunks) > 1
    assert chunks[0].start == 0
    assert chunks[-1].end == 100
    assert chunks[1].start < chunks[0].end  # overlap
    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_empty_input():
    assert chunk_segments("v", []) == []


def test_one_oversized_segment_is_kept():
    chunks = chunk_segments("v", [Segment(text="a" * 5000, start=0, end=5)], max_chars=200)
    assert len(chunks) == 1
