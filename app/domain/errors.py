class DomainValidationError(Exception):
    """Raised when incoming input violates domain rules."""


class UnsupportedUrlError(DomainValidationError):
    """Raised when a URL is not recognized as a supported YouTube URL."""


class DownloaderExecutionError(Exception):
    """Raised when the downloader adapter fails to execute successfully."""


class OcrProcessingError(Exception):
    """Raised when OCR frame sampling or text extraction fails."""
