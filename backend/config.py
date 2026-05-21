"""
Configuration module - loads environment variables and provides app-wide settings.
"""

import os
from dotenv import load_dotenv

# Load .env from the project root
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))


def _parse_csv(value: str) -> list[str]:
    """Split comma-separated values into a clean list."""
    return [item.strip() for item in value.split(",") if item.strip()]


def _parse_optional_float(value: str) -> float | None:
    """Parse float values while allowing empty input."""
    raw = value.strip()
    if not raw:
        return None
    return float(raw)


class Settings:
    """Central configuration pulled from environment variables."""

    def __init__(self) -> None:
        # Google Gemini
        self.GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")

        # Embedding model
        self.EMBEDDING_MODEL: str = os.getenv(
            "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
        )

        # ChromaDB persistence directory
        self.CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

        # LLM settings
        self.LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.5-flash")
        self.LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))

        # Text chunking settings
        self.CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
        self.CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))

        # API / frontend integration settings
        self.CORS_ORIGINS: list[str] = _parse_csv(
            os.getenv(
                "CORS_ORIGINS",
                "http://localhost:8501,http://127.0.0.1:8501",
            )
        )

        # Retriever settings
        self.RETRIEVER_K: int = int(os.getenv("RETRIEVER_K", "4"))
        self.RETRIEVER_SCORE_THRESHOLD: float | None = _parse_optional_float(
            os.getenv("RETRIEVER_SCORE_THRESHOLD", "")
        )


settings = Settings()
