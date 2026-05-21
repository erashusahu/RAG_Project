"""
Embedding and Vector Store Module.

Responsibilities:
  - Initialize HuggingFace embedding model
  - Create or load a ChromaDB collection per video
  - Store text chunks as embeddings
  - Provide a LangChain retriever backed by the vector store
"""

import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from backend.config import settings
from backend.exceptions import VideoNotIndexedError

# Singleton embedding model - loaded once and reused
_embedding_model = None


def _collection_name(video_id: str) -> str:
    return f"video_{video_id}"


_chroma_client_instance = None


def _chroma_client() -> chromadb.PersistentClient:
    global _chroma_client_instance
    if _chroma_client_instance is None:
        _chroma_client_instance = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    return _chroma_client_instance


def _collection_exists(collection_name: str) -> bool:
    client = _chroma_client()
    names = {
        item.name if hasattr(item, "name") else str(item)
        for item in client.list_collections()
    }
    return collection_name in names


def get_embedding_model() -> HuggingFaceEmbeddings:
    """Return a cached HuggingFace embedding model instance."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embedding_model


def store_chunks(chunks: list[str] | list[dict], video_id: str) -> Chroma:
    """
    Embed *chunks* and persist them in a ChromaDB collection for the video.
    Each chunk can be either a plain string or a dict: {"text": str, "start_time": float}.

    Existing data for the same video is replaced to keep ingestion idempotent.
    """
    if not chunks:
        raise ValueError("Cannot store embeddings for an empty chunk list.")

    collection_name = _collection_name(video_id)
    client = _chroma_client()

    if _collection_exists(collection_name):
        client.delete_collection(name=collection_name)

    embeddings = get_embedding_model()
    vectorstore = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        client=client,
    )

    texts = []
    metadatas = []
    for idx, chunk in enumerate(chunks):
        if isinstance(chunk, dict):
            text = chunk["text"]
            start_time = chunk.get("start_time", 0.0)
        else:
            text = chunk
            start_time = 0.0

        texts.append(text)
        metadatas.append({
            "video_id": video_id,
            "chunk_index": idx,
            "start_time": start_time
        })

    ids = [f"{video_id}_{idx}" for idx in range(len(chunks))]
    vectorstore.add_texts(texts=texts, metadatas=metadatas, ids=ids)
    return vectorstore



def load_vectorstore(video_id: str) -> Chroma:
    """Load an existing ChromaDB collection for *video_id*."""
    collection_name = _collection_name(video_id)
    if not _collection_exists(collection_name):
        raise VideoNotIndexedError(
            f"Video '{video_id}' has not been processed yet. Run /process-video first."
        )

    embeddings = get_embedding_model()
    return Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        client=_chroma_client(),
    )


def get_retriever(video_id: str, k: int | None = None):
    """
    Return a LangChain retriever for the specified video's collection.

    If RETRIEVER_SCORE_THRESHOLD is set, similarity threshold search is used.
    Otherwise, standard top-k similarity search is used.
    """
    vectorstore = load_vectorstore(video_id)

    search_k = max(1, k if k is not None else settings.RETRIEVER_K)
    score_threshold = settings.RETRIEVER_SCORE_THRESHOLD

    if score_threshold is not None:
        return vectorstore.as_retriever(
            search_type="similarity_score_threshold",
            search_kwargs={"k": search_k, "score_threshold": score_threshold},
        )

    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": search_k},
    )
