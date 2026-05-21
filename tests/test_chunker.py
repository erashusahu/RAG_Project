import unittest

from backend.chunker import chunk_transcript_segments
from backend.config import settings


class ChunkerTests(unittest.TestCase):
    def setUp(self):
        # Override settings for tests
        self.old_size = settings.CHUNK_SIZE
        self.old_overlap = settings.CHUNK_OVERLAP
        settings.CHUNK_SIZE = 50
        settings.CHUNK_OVERLAP = 10

    def tearDown(self):
        # Restore settings
        settings.CHUNK_SIZE = self.old_size
        settings.CHUNK_OVERLAP = self.old_overlap

    def test_chunk_transcript_segments_empty(self):
        self.assertEqual(chunk_transcript_segments([]), [])

    def test_chunk_transcript_segments_basic(self):
        segments = [
            {"text": "hello standard", "start": 0.0},
            {"text": "world second part", "start": 5.5},
            {"text": "third segment text", "start": 12.2},
        ]
        chunks = chunk_transcript_segments(segments)
        
        # Verify that chunks are formatted correctly and maintain first segment start times
        self.assertTrue(len(chunks) >= 1)
        for chunk in chunks:
            self.assertIn("text", chunk)
            self.assertIn("start_time", chunk)
            self.assertIsInstance(chunk["text"], str)
            self.assertIsInstance(chunk["start_time"], float)

        # First chunk should start at 0.0
        self.assertEqual(chunks[0]["start_time"], 0.0)


if __name__ == "__main__":
    unittest.main()
