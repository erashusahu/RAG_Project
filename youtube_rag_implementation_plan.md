# YouTube RAG Chatbot — Implementation Plan

## Frontend: Streamlit
## Backend: FastAPI

---

# 1. Project Overview

## Objective
Build an AI-powered YouTube chatbot using RAG (Retrieval-Augmented Generation) that allows users to:

- Paste YouTube URL
- Extract transcript
- Ask questions from video content
- Get contextual AI answers

---

# 2. Updated Tech Stack

## Frontend

| Technology | Purpose |
|---|---|
| Streamlit | UI Dashboard |
| Streamlit Chat | Chat Interface |
| Requests | API Communication |

---

## Backend

| Technology | Purpose |
|---|---|
| FastAPI | API Backend |
| LangChain | RAG Orchestration |
| Python | Core Language |

---

## AI Stack

| Technology | Purpose |
|---|---|
| Gemini 1.5 Flash | LLM |
| HuggingFace Embeddings | Embeddings |
| ChromaDB | Vector Database |

---

# 3. System Architecture

```text
                USER
                  ↓
         Streamlit Frontend
                  ↓
            FastAPI Backend
                  ↓
        YouTube Transcript API
                  ↓
            Text Chunking
                  ↓
        HuggingFace Embeddings
                  ↓
               ChromaDB
                  ↓
              Retriever
                  ↓
           Prompt Template
                  ↓
         Gemini 1.5 Flash
                  ↓
            AI Response
                  ↓
         Streamlit Chat UI
```

---

# 4. Core Problem Statement

Users spend too much time watching long YouTube videos to find small information.

This project enables:
- semantic understanding of video content
- conversational interaction with videos
- instant contextual answers

using RAG architecture.

---

# 5. Complete RAG Flow

## INGESTION PIPELINE

```text
YouTube URL
    ↓
Transcript Extraction
    ↓
Text Cleaning
    ↓
Chunking
    ↓
Embedding Generation
    ↓
Store in ChromaDB
```

## QUERY PIPELINE

```text
User Question
    ↓
Convert to Embedding
    ↓
Retriever
    ↓
Most Relevant Chunks
    ↓
Prompt Template
    ↓
Gemini LLM
    ↓
Final Response
```

---

# 6. Recommended Tech Stack

- Frontend: Streamlit
- Backend: FastAPI
- LLM: Gemini 1.5 Flash
- Embeddings: HuggingFace
- Vector DB: ChromaDB
- Framework: LangChain

---

# 7. Folder Structure

```text
youtube-rag-chatbot/
│
├── backend/
├── frontend/
├── chroma_db/
├── .env
├── requirements.txt
└── README.md
```

---

# 8. API Endpoints

## Process Video

POST /process-video

## Chat Endpoint

POST /chat

---

# 9. Development Phases

## Phase 1
- Project setup
- Gemini configuration
- Streamlit setup

## Phase 2
- Transcript extraction
- Text chunking

## Phase 3
- Embedding generation
- ChromaDB integration

## Phase 4
- Retriever pipeline
- Prompt engineering

## Phase 5
- Streamlit UI integration
- Chat interface

## Phase 6
- Optimization
- Deployment

---

# 10. MVP Features

- YouTube transcript extraction
- Semantic search
- RAG pipeline
- Gemini integration
- Streamlit frontend
- FastAPI backend
- ChromaDB vector storage

---

# 11. Estimated Timeline

| Phase | Duration |
|---|---|
| Setup | 1 Day |
| Transcript Pipeline | 1 Day |
| Embeddings + ChromaDB | 1 Day |
| Retriever + Gemini | 1 Day |
| Frontend | 2 Days |
| Testing | 1 Day |

Total Estimated Time: 7 Days
