"""Project-specific exception types for clearer API error handling."""


class TranscriptUnavailableError(Exception):
    """Raised when a transcript cannot be retrieved for a video."""


class VideoNotIndexedError(Exception):
    """Raised when querying a video that has not been indexed in ChromaDB."""
