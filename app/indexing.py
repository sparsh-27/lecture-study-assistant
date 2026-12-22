from app.chunking import chunk_segments
from app.llm import embed_documents


def index_video(store, video_id, segments, lang) -> int:
    chunks = chunk_segments(video_id, segments)
    if not chunks:
        raise ValueError("The transcript is empty.")
    store.add_chunks(chunks, embed_documents([c.text for c in chunks]))
    store.save_video(video_id, segments, lang)  # last, so a failed run is retried
    return len(chunks)
