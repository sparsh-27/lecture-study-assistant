from app.pinpoint import pinpoint
from app.schemas import Answer, Citation

SEGMENTS = [{"text": t, "start": s, "end": s + 5} for s, t in [
    (100, "modern variants still have plenty of complexity"),
    (120, "it can learn to recognize handwritten digits"),
    (145, "the input layer has 784 neurons"),
    (160, "that is all for now")]]


class FakeStore:
    def get_video(self, video_id):
        return {"segments": SEGMENTS}


def run(text, start=100):
    cite = Citation(n=1, video_id="v", start=start, end=170, quote="q")
    return pinpoint(Answer(text=text, citations=[cite]), FakeStore()).citations[0].start


def test_moves_to_the_matching_line():
    assert run("The input layer has 784 neurons [1].") == 143  # 2 s of lead-in


def test_uses_the_sentence_that_cites_it():
    assert run("Digits are handwritten. The input layer has 784 neurons [1, 2].") == 143


def test_weak_match_keeps_passage_start():
    assert run("Isme bahut saare neurons hote hain [1].") == 100


def test_never_starts_before_the_passage():
    assert run("Modern variants have plenty of complexity [1].") == 100


def test_no_timestamps_left_alone():
    assert run("The input layer has 784 neurons [1].", start=None) is None
