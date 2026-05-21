import unittest

from backend.transcript import _clean_text, extract_video_id


class TranscriptTests(unittest.TestCase):
    def test_extract_video_id_watch_url(self):
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        self.assertEqual(extract_video_id(url), "dQw4w9WgXcQ")

    def test_extract_video_id_short_url(self):
        url = "https://youtu.be/dQw4w9WgXcQ?t=43"
        self.assertEqual(extract_video_id(url), "dQw4w9WgXcQ")

    def test_extract_video_id_embed_url(self):
        url = "https://www.youtube.com/embed/dQw4w9WgXcQ"
        self.assertEqual(extract_video_id(url), "dQw4w9WgXcQ")

    def test_extract_video_id_raw(self):
        self.assertEqual(extract_video_id("dQw4w9WgXcQ"), "dQw4w9WgXcQ")

    def test_extract_video_id_invalid(self):
        self.assertIsNone(extract_video_id("https://example.com/video"))

    def test_clean_text_collapses_whitespace(self):
        self.assertEqual(_clean_text(" hello\n\nworld\t "), "hello world")


if __name__ == "__main__":
    unittest.main()
