from urllib.parse import urlparse

from app.domain.errors import DomainValidationError, UnsupportedUrlError


class YouTubeUrlRules:
    SUPPORTED_HOSTS = {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "youtu.be",
    }

    def validate(self, url: str) -> None:
        if not url:
            raise DomainValidationError("A URL is required.")

        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            raise DomainValidationError("URL must use http or https.")

        host = parsed.netloc.lower()
        if host not in self.SUPPORTED_HOSTS:
            raise UnsupportedUrlError("Only YouTube URLs are supported.")
