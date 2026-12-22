from app.schemas import Chunk, Segment


def chunk_segments(video_id, segments, max_chars=1000, overlap_chars=200) -> list[Chunk]:
    chunks: list[Chunk] = []
    i = 0
    while i < len(segments):
        j, size = i, 0
        while j < len(segments) and (j == i or size + len(segments[j].text) <= max_chars):
            size += len(segments[j].text) + 1
            j += 1
        part: list[Segment] = segments[i:j]
        chunks.append(Chunk(
            video_id=video_id,
            index=len(chunks),
            text=" ".join(s.text.strip() for s in part),
            start=part[0].start,
            end=part[-1].end,
        ))
        if j >= len(segments):
            break
        # step back to overlap, but always move forward
        k, back = j, 0
        while k - 1 > i and back + len(segments[k - 1].text) <= overlap_chars:
            back += len(segments[k - 1].text)
            k -= 1
        i = k
    return chunks
