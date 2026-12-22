from app.indexing import index_video
from app.schemas import Segment
from tests.conftest import fake_vec


def test_index_and_search(store):
    index_video(store, "aaaaaaaaaaa", [Segment(text="gradient descent lowers loss", start=0, end=5)], "en")
    index_video(store, "bbbbbbbbbbb", [Segment(text="mitochondria make energy", start=0, end=5)], "en")
    assert store.has_video("aaaaaaaaaaa")
    assert not store.has_video("ccccccccccc")
    for mode in ("dense", "hybrid"):
        hits = store.search(fake_vec("gradient descent"), "gradient descent",
                            ["aaaaaaaaaaa", "bbbbbbbbbbb"], mode, 2)
        assert hits[0].chunk.video_id == "aaaaaaaaaaa"


def test_search_is_limited_to_given_videos(store):
    index_video(store, "aaaaaaaaaaa", [Segment(text="gradient descent", start=0, end=5)], "en")
    assert store.search(fake_vec("gradient"), "gradient", ["bbbbbbbbbbb"], "hybrid", 5) == []


def test_reindex_does_not_duplicate(store):
    seg = [Segment(text="hello world", start=0, end=5)]
    index_video(store, "aaaaaaaaaaa", seg, "en")
    index_video(store, "aaaaaaaaaaa", seg, "en")
    assert len(store.search(fake_vec("hello"), "hello", ["aaaaaaaaaaa"], "dense", 10)) == 1
