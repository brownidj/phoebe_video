import unittest

from app.domain.errors import DomainValidationError, UnsupportedUrlError
from app.domain.youtube_url_rules import YouTubeUrlRules


class TestYouTubeUrlRules(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = YouTubeUrlRules()

    def test_accepts_standard_youtube_url(self) -> None:
        self.rules.validate("https://www.youtube.com/watch?v=abc123")

    def test_rejects_empty_url(self) -> None:
        with self.assertRaises(DomainValidationError):
            self.rules.validate("")

    def test_rejects_unsupported_host(self) -> None:
        with self.assertRaises(UnsupportedUrlError):
            self.rules.validate("https://vimeo.com/123")


if __name__ == "__main__":
    unittest.main()
