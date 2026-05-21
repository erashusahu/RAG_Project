"""
FastAPI backend for the YouTube RAG chatbot.

Endpoints:
  POST /process-video  -> extract transcript, chunk text, embed, store in ChromaDB
  POST /chat           -> answer questions against a processed video
  GET  /health         -> simple health check
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.chunker import chunk_text, chunk_transcript_segments
from backend.config import settings
from backend.embeddings import store_chunks
from backend.exceptions import TranscriptUnavailableError, VideoNotIndexedError
from backend.rag_pipeline import ask_question
from backend.transcript import extract_video_id, fetch_transcript

app = FastAPI(
    title="YouTube RAG Chatbot API",
    description="Ask questions about any YouTube video using RAG and Gemini",
    version="1.1.0",
)

# Restrict origins via environment setting (safe default for local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class ProcessVideoRequest(BaseModel):
    youtube_url: str = Field(..., description="Full YouTube video URL")


class ProcessVideoResponse(BaseModel):
    video_id: str
    num_chunks: int
    message: str


class ChatRequest(BaseModel):
    video_id: str = Field(..., description="Video ID returned by /process-video")
    question: str = Field(..., description="User question about the video")


class SourceChunk(BaseModel):
    text: str
    start_time: float


class ChatResponse(BaseModel):
    answer: str
    source_chunks: list[SourceChunk]


@app.get("/health")
async def health_check():
    """Simple liveness probe."""
    return {
        "status": "healthy",
        "service": "YouTube RAG Chatbot API",
        "llm_model": settings.LLM_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
    }


@app.post("/process-video", response_model=ProcessVideoResponse)
async def process_video(request: ProcessVideoRequest):
    """Ingest a YouTube video into the vector store."""
    video_id = extract_video_id(request.youtube_url)
    if not video_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid YouTube URL. Could not extract video ID.",
        )

    try:
        transcript = fetch_transcript(video_id)
    except TranscriptUnavailableError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    chunks = chunk_transcript_segments(transcript)
    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="Transcript could not be chunked. Please try another video.",
        )

    try:
        store_chunks(chunks, video_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to store embeddings: {exc}",
        ) from exc

    return ProcessVideoResponse(
        video_id=video_id,
        num_chunks=len(chunks),
        message=f"Successfully processed video. Created {len(chunks)} chunks.",
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Answer a user question using RAG against a processed video."""
    if not request.video_id.strip():
        raise HTTPException(status_code=400, detail="video_id is required.")

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="question is required.")

    try:
        result = ask_question(request.video_id.strip(), request.question)
    except VideoNotIndexedError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating answer: {exc}",
        ) from exc

    return ChatResponse(
        answer=result["answer"],
        source_chunks=result["source_chunks"],
    )
