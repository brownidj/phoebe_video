from typing import Protocol


class OcrEnginePort(Protocol):
    def extract_text(self, image_bytes: bytes, language: str) -> str:
        """Extracts text from image bytes."""
