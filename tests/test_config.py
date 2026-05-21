import unittest

from backend.config import _parse_csv, _parse_optional_float


class ConfigHelpersTests(unittest.TestCase):
    def test_parse_csv_strips_whitespace_and_empty_values(self):
        self.assertEqual(
            _parse_csv(" http://a.com, ,http://b.com ,, "),
            ["http://a.com", "http://b.com"],
        )

    def test_parse_optional_float_empty_returns_none(self):
        self.assertIsNone(_parse_optional_float("  "))

    def test_parse_optional_float_parses_number(self):
        self.assertEqual(_parse_optional_float("0.75"), 0.75)


if __name__ == "__main__":
    unittest.main()
