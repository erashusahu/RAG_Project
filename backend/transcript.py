"""
YouTube Transcript Extraction Module.

Handles:
  - Extracting video ID from common YouTube URL formats
  - Fetching transcript text through youtube_transcript_api
  - Cleaning transcript text for chunking
"""

import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi

from backend.exceptions import TranscriptUnavailableError

_YT_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{11}$")


def extract_video_id(url: str) -> str | None:
    """
    Extract a YouTube video ID from a URL or raw ID.

    Supports:
      - https://www.youtube.com/watch?v=VIDEO_ID
      - https://youtu.be/VIDEO_ID
      - https://www.youtube.com/embed/VIDEO_ID
      - https://www.youtube.com/v/VIDEO_ID
      - VIDEO_ID (11-char raw ID)
    """
    if not url:
        return None

    candidate = url.strip()
    if _YT_ID_PATTERN.fullmatch(candidate):
        return candidate

    parsed = urlparse(candidate)
    host = parsed.netloc.lower()
    path = parsed.path.strip("/")

    if "youtube.com" in host:
        query_video_id = parse_qs(parsed.query).get("v", [None])[0]
        if query_video_id and _YT_ID_PATTERN.fullmatch(query_video_id):
            return query_video_id

        path_parts = path.split("/")
        if len(path_parts) >= 2 and path_parts[0] in {"embed", "v", "shorts"}:
            segment_id = path_parts[1]
            if _YT_ID_PATTERN.fullmatch(segment_id):
                return segment_id

    if "youtu.be" in host and path:
        short_id = path.split("/")[0]
        if _YT_ID_PATTERN.fullmatch(short_id):
            return short_id

    # Last fallback: find any valid ID pattern after known markers.
    match = re.search(r"(?:v=|/v/|/embed/|youtu\.be/|/shorts/)([a-zA-Z0-9_-]{11})", candidate)
    if match:
        return match.group(1)

    return None


def fetch_transcript(video_id: str) -> list[dict]:
    """
    Fetch and return the structured transcript segment list for a given YouTube video ID.
    Each segment contains 'text' (cleaned string) and 'start' (float seconds).

    It tries English first, then falls back to translation (if possible), 
    and finally falls back to the first available language (e.g., Hindi) if no English version exists.

    Raises TranscriptUnavailableError when retrieval fails.
    """
    try:
        raw_segments = None

        # Try modern API interface (e.g., v1.2.4)
        if hasattr(YouTubeTranscriptApi, "fetch"):
            api = YouTubeTranscriptApi()
            try:
                # Try English first
                fetched = api.fetch(video_id, languages=('en',))
                raw_segments = fetched.to_raw_data()
            except Exception:
                # English failed, look for other available languages
                try:
                    tl = api.list(video_id)
                    chosen_transcript = None
                    for t in tl:
                        if t.language_code == 'en':
                            chosen_transcript = t
                            break
                    if not chosen_transcript:
                        # Try translating any translatable transcript to English
                        for t in tl:
                            if t.is_translatable:
                                try:
                                    chosen_transcript = t.translate('en')
                                    break
                                except Exception:
                                    pass
                    if not chosen_transcript:
                        # Fallback to the first available language (e.g. Hindi)
                        transcripts = list(tl)
                        if transcripts:
                            chosen_transcript = transcripts[0]
                    
                    if chosen_transcript:
                        raw_segments = chosen_transcript.fetch()
                        if raw_segments and not isinstance(raw_segments[0], dict):
                            raw_segments = [
                                {
                                    "text": snippet.text,
                                    "start": snippet.start,
                                    "duration": snippet.duration
                                }
                                for snippet in raw_segments
                            ]
                except Exception as inner_exc:
                    raise TranscriptUnavailableError(
                        f"Failed to find fallback transcripts: {inner_exc}"
                    )

        # Try legacy API interface (e.g., v0.6.x)
        elif hasattr(YouTubeTranscriptApi, "get_transcript"):
            try:
                raw_segments = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
            except Exception:
                if hasattr(YouTubeTranscriptApi, "list_transcripts"):
                    try:
                        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
                        chosen_transcript = None
                        try:
                            chosen_transcript = transcript_list.find_transcript(['en'])
                        except Exception:
                            # Not found in English, try to translate
                            for t in transcript_list:
                                if t.is_translatable:
                                    try:
                                        chosen_transcript = t.translate('en')
                                        break
                                    except Exception:
                                        pass
                        if not chosen_transcript:
                            # Fallback to first available
                            available = list(transcript_list)
                            if available:
                                chosen_transcript = available[0]

                        if chosen_transcript:
                            raw_segments = chosen_transcript.fetch()
                    except Exception as inner_exc:
                        raise TranscriptUnavailableError(
                            f"Failed to retrieve fallback transcripts in legacy mode: {inner_exc}"
                        )

        if not raw_segments:
            raise TranscriptUnavailableError(
                f"No transcript found or supported for video '{video_id}'."
            )

    except Exception as exc:
        if isinstance(exc, TranscriptUnavailableError):
            raise exc
        raise TranscriptUnavailableError(
            f"Could not retrieve transcript for video '{video_id}': {exc}"
        ) from exc

    cleaned_list = []
    for segment in raw_segments:
        text = segment.get("text")
        if text:
            cleaned_text = _clean_text(text)
            if cleaned_text:
                cleaned_list.append({
                    "text": cleaned_text,
                    "start": float(segment.get("start", 0.0))
                })

    if not cleaned_list:
        raise TranscriptUnavailableError(
            f"Transcript for video '{video_id}' is empty after cleaning."
        )
    return cleaned_list


def _clean_text(text: str) -> str:
    """Basic text cleaning: collapse whitespace and trim ends."""
    return re.sub(r"\s+", " ", text).strip()

