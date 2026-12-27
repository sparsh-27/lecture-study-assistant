from functools import lru_cache

import onnxruntime as ort
from flashrank import Ranker, RerankRequest
from flashrank.Config import model_file_map

from app.config import settings
from app.llm import embed_query
from app.schemas import Hit


# all 20 at once needs about 900 MB; two at a time stays near 280 MB, within a free server
RERANK_BATCH = 2


@lru_cache
def _ranker():
    ranker = Ranker(model_name=settings.rerank_model, cache_dir="models_cache", max_length=512)
    # by default there is one thread per core of the host; on a shared free server with a
    # fraction of one CPU those threads fight each other and a question takes over a minute
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    ranker.session = ort.InferenceSession(str(ranker.model_dir / model_file_map[settings.rerank_model]),
                                          sess_options=options)
    return ranker


def _rerank(query, hits):
    passages = [{"id": i, "text": h.chunk.text} for i, h in enumerate(hits)]
    ranked = []
    for i in range(0, len(passages), RERANK_BATCH):
        batch = RerankRequest(query=query, passages=passages[i:i + RERANK_BATCH])
        ranked += _ranker().rerank(batch)
    ranked.sort(key=lambda r: r["score"], reverse=True)
    return [Hit(chunk=hits[r["id"]].chunk, score=float(r["score"])) for r in ranked]


def retrieve(store, query, video_ids, mode="rerank", k=5):
    hits = store.search(embed_query(query), query, video_ids,
                        "dense" if mode == "dense" else "hybrid", 20 if mode == "rerank" else k)
    if mode == "rerank" and hits:
        hits = _rerank(query, hits)
    return hits[:k]
