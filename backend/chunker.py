"""
Text Chunking Module.

Splits long transcript text into overlapping chunks suitable for embedding
and semantic retrieval, using LangChain's RecursiveCharacterTextSplitter.
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.config import settings


def chunk_text(text: str) -> list[str]:
    """
    Split *text* into overlapping chunks.

    Uses CHUNK_SIZE and CHUNK_OVERLAP from settings.
    Returns a list of plain-text chunks.
    """
    if not text or not text.strip():
        return []

    if settings.CHUNK_OVERLAP >= settings.CHUNK_SIZE:
        raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_text(text)


def chunk_transcript_segments(segments: list[dict]) -> list[dict]:
    """
    Split a list of transcript segments into larger chunks of approximately
    settings.CHUNK_SIZE characters, respecting word boundaries and segment bounds,
    and recording the exact 'start_time' of the first segment in each chunk.
    """
    if not segments:
        return []

    chunk_size = settings.CHUNK_SIZE
    chunk_overlap = settings.CHUNK_OVERLAP

    if chunk_overlap >= chunk_size:
        raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE.")

    chunks = []
    current_segments = []
    current_len = 0

    for seg in segments:
        text = seg.get("text", "").strip()
        if not text:
            continue

        # If adding this segment exceeds chunk_size and we already have some segments
        if current_len + len(text) > chunk_size and current_segments:
            # Create a chunk from current segments
            chunk_text = " ".join(s["text"] for s in current_segments)
            start_time = current_segments[0]["start"]
            chunks.append({
                "text": chunk_text,
                "start_time": start_time
            })

            # To handle overlap, keep the last few segments whose total length is up to chunk_overlap
            overlap_segments = []
            overlap_len = 0
            for s in reversed(current_segments):
                if overlap_len + len(s["text"]) <= chunk_overlap:
                    overlap_segments.insert(0, s)
                    overlap_len += len(s["text"]) + 1 # +1 for space
                else:
                    break
            current_segments = overlap_segments
            current_len = overlap_len

        current_segments.append(seg)
        current_len += len(text) + 1 # +1 for space

    if current_segments:
        chunk_text = " ".join(s["text"] for s in current_segments)
        start_time = current_segments[0]["start"]
        chunks.append({
            "text": chunk_text,
            "start_time": start_time
        })

    return chunks

