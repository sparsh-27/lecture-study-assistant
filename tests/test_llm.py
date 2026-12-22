import pytest
from google.genai import errors

from app import llm


def fail(code):
    def _f(*a):
        raise errors.APIError(code, {"error": {"message": "x"}})
    return _f


def test_backup_used_on_quota(monkeypatch):
    monkeypatch.setattr(llm, "_gemini", fail(429))
    monkeypatch.setattr(llm, "_groq", lambda s, p: ("hi", "groq", 3))
    assert llm.generate("s", "p") == ("hi", "groq", 3)


def test_bad_request_is_not_hidden(monkeypatch):
    monkeypatch.setattr(llm, "_gemini", fail(400))
    with pytest.raises(errors.APIError):
        llm.generate("s", "p")


def test_both_fail(monkeypatch):
    monkeypatch.setattr(llm, "_gemini", fail(429))

    def down(s, p):
        raise RuntimeError("down")
    monkeypatch.setattr(llm, "_groq", down)
    with pytest.raises(llm.QuotaError):
        llm.generate("s", "p")
