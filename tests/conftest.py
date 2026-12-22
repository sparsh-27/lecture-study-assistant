import hashlib

import pytest
from qdrant_client import QdrantClient

from app import indexing
from app.store import Store


def fake_vec(text):
    v = [0.0] * 768
    for word in text.lower().split():
        v[int(hashlib.md5(word.encode()).hexdigest(), 16) % 768] += 1.0
    v[0] += 0.001
    return v


@pytest.fixture
def store(monkeypatch):
    monkeypatch.setattr(indexing, "embed_documents", lambda ts: [fake_vec(t) for t in ts])
    return Store(QdrantClient(":memory:"))
