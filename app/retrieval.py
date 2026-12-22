from functools import lru_cache

from flashrank import Ranker, RerankRequest

from app.config import settings
from app.llm import embed_query
from app.schemas import Hit


@lru_cache
def _ranker():
    return Ranker(model_name=settings.rerank_model, cache_dir="models_cache", max_length=512)


def _rerank(query, hits):
    passages = [{"id": i, "text": h.chunk.text} for i, h in enumerate(hits)]
    ranked = _ranker().rerank(RerankRequest(query=query, passages=passages))
    return [Hit(chunk=hits[r["id"]].chunk, score=float(r["score"])) for r in ranked]


def retrieve(store, query, video_ids, mode="rerank", k=5):
    hits = store.search(embed_query(query), query, video_ids,
                        "dense" if mode == "dense" else "hybrid", 20 if mode == "rerank" else k)
    if mode == "rerank" and hits:
        hits = _rerank(query, hits)
    return hits[:k]
