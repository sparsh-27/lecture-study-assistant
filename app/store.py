import time
import uuid

from fastembed import SparseTextEmbedding
from qdrant_client import QdrantClient, models

from app.config import settings
from app.schemas import Chunk, Hit


def _id(*parts):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "/".join(map(str, parts))))


class Store:
    def __init__(self, client: QdrantClient):
        self.client = client
        self.bm25 = SparseTextEmbedding("Qdrant/bm25", cache_dir="models_cache")
        self._ensure()

    def _ensure(self):
        if not self.client.collection_exists("chunks"):
            self.client.create_collection(
                "chunks",
                vectors_config={"dense": models.VectorParams(size=768, distance=models.Distance.COSINE)},
                sparse_vectors_config={"sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)})
            self.client.create_payload_index("chunks", "video_id", models.PayloadSchemaType.KEYWORD)
        for name in ("videos", "events"):
            if not self.client.collection_exists(name):
                self.client.create_collection(
                    name, vectors_config=models.VectorParams(size=1, distance=models.Distance.DOT))

    def _put(self, collection, pid, payload):
        self.client.upsert(collection, [models.PointStruct(id=pid, vector=[1.0], payload=payload)])

    def get_video(self, video_id):
        r = self.client.retrieve("videos", [_id(video_id)])
        return r[0].payload if r else None

    def has_video(self, video_id):
        return self.get_video(video_id) is not None

    def save_video(self, video_id, segments, lang):
        self._put("videos", _id(video_id),
                  {"video_id": video_id, "lang": lang, "segments": [s.model_dump() for s in segments]})

    def add_chunks(self, chunks, dense):
        sparse = self.bm25.embed([c.text for c in chunks])
        self.client.upsert("chunks", [
            models.PointStruct(
                id=_id(c.video_id, c.index),
                vector={"dense": d, "sparse": models.SparseVector(**s.as_object())},
                payload=c.model_dump())
            for c, d, s in zip(chunks, dense, sparse)])

    def search(self, dense, text, video_ids, mode, limit):
        flt = models.Filter(must=[models.FieldCondition(
            key="video_id", match=models.MatchAny(any=video_ids))])
        if mode == "dense":
            r = self.client.query_points("chunks", query=dense, using="dense",
                                         query_filter=flt, limit=limit)
        else:
            q = next(iter(self.bm25.query_embed(text)))
            r = self.client.query_points(
                "chunks",
                prefetch=[
                    models.Prefetch(query=dense, using="dense", filter=flt, limit=limit * 2),
                    models.Prefetch(query=models.SparseVector(**q.as_object()), using="sparse",
                                    filter=flt, limit=limit * 2)],
                query=models.FusionQuery(fusion=models.Fusion.RRF), limit=limit)
        return [Hit(chunk=Chunk(**p.payload), score=p.score) for p in r.points]

    def spread(self, video_ids, limit):
        """Passages taken at even intervals through each lecture, first and last included."""
        each = max(2, limit // len(video_ids))
        hits = []
        for video_id in video_ids:
            flt = models.Filter(must=[models.FieldCondition(
                key="video_id", match=models.MatchValue(value=video_id))])
            points, _ = self.client.scroll("chunks", scroll_filter=flt, limit=1000)
            chunks = sorted((Chunk(**p.payload) for p in points), key=lambda c: c.index)
            if len(chunks) > each:
                step = (len(chunks) - 1) / (each - 1)
                chunks = [chunks[round(i * step)] for i in range(each)]
            hits += [Hit(chunk=c, score=0.0) for c in chunks]
        return hits

    def log(self, kind, data):
        self._put("events", str(uuid.uuid4()), {"kind": kind, "time": time.time(), **data})

    def ping(self):
        self.client.get_collections()


def make_store() -> Store:
    return Store(QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key))
