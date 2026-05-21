# YouTube RAG Chatbot

Ask questions about any YouTube video using Retrieval-Augmented Generation (RAG).

## Stack

- Frontend: Streamlit
- Backend: FastAPI
- LLM: Gemini (`gemini-1.5-flash` by default)
- Embeddings: HuggingFace (`sentence-transformers/all-MiniLM-L6-v2`)
- Vector store: ChromaDB
- Orchestration: LangChain

## How It Works

1. You submit a YouTube URL.
2. The backend extracts `video_id` and fetches the transcript segments with start-time metadata.
3. Transcript segments are grouped into overlapping chunks (retaining each chunk's initial video start time).
4. Chunks are embedded and stored in a Chroma collection with start-time metadata.
5. Chat questions retrieve top chunks and pass them to Gemini.
6. The API returns the answer plus source chunks containing timestamps.
7. The Streamlit frontend renders clickable YouTube jump-links for each source chunk.

## Setup

```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env
# then edit .env and set GOOGLE_API_KEY

# 4. Start backend
uvicorn backend.main:app --reload --port 8000

# 5. Start frontend (new terminal)
streamlit run frontend/app.py
```

## Environment Variables

Required:
- `GOOGLE_API_KEY`

Common optional:
- `EMBEDDING_MODEL` (default: `sentence-transformers/all-MiniLM-L6-v2`)
- `CHROMA_PERSIST_DIR` (default: `./chroma_db`)
- `LLM_MODEL` (default: `gemini-1.5-flash`)
- `LLM_TEMPERATURE` (default: `0.3`)
- `CHUNK_SIZE` (default: `1000`)
- `CHUNK_OVERLAP` (default: `200`)
- `CORS_ORIGINS` (default: `http://localhost:8501,http://127.0.0.1:8501`)
- `RETRIEVER_K` (default: `4`)
- `RETRIEVER_SCORE_THRESHOLD` (empty by default; set e.g. `0.45` to enable threshold retrieval)
- `RAG_API_BASE_URL` (frontend process env, default: `http://localhost:8000`)

## API Endpoints

- `GET /health`
- `POST /process-video`
- `POST /chat`

### `POST /process-video`
Request body:
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=..."
}
```

Response:
```json
{
  "video_id": "...",
  "num_chunks": 42,
  "message": "Successfully processed video. Created 42 chunks."
}
```

### `POST /chat`
Request body:
```json
{
  "video_id": "...",
  "question": "What are the key takeaways?"
}
```

Response:
```json
{
  "answer": "...",
  "source_chunks": [
    {
      "text": "...",
      "start_time": 42.5
    }
  ]
}
```

## Behavior Notes

- Reprocessing the same video now replaces old embeddings for that video.
- Asking questions for an unprocessed video returns HTTP `404`.
- Empty questions return HTTP `400`.

## Run Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```
