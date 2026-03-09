from app.config.debug_settings import DebugLogger
from app.domain.errors import OcrProcessingError


class GoogleVisionOcrEngine:
    def __init__(self, debug_logger: DebugLogger) -> None:
        self._debug_logger = debug_logger
        self._client = None

    def extract_text(self, image_bytes: bytes, language: str) -> str:
        vision = self._import_vision()
        client = self._get_client(vision)
        hints = self._build_language_hints(language)

        image = vision.Image(content=image_bytes)
        context = vision.ImageContext(language_hints=hints) if hints else None

        try:
            response = client.document_text_detection(image=image, image_context=context)
        except Exception as error:  # pragma: no cover - third-party runtime exceptions
            raise OcrProcessingError(f"Google Vision OCR request failed: {error}") from error

        if response.error.message:
            raise OcrProcessingError(f"Google Vision OCR error: {response.error.message}")

        if response.full_text_annotation and response.full_text_annotation.text:
            text = response.full_text_annotation.text.strip()
        elif response.text_annotations:
            text = response.text_annotations[0].description.strip()
        else:
            text = ""

        self._debug_logger.log("Ran Google Vision OCR")
        return self._dedupe_lines(text)

    def _import_vision(self):
        try:
            from google.cloud import vision
        except ModuleNotFoundError as error:
            raise OcrProcessingError(
                "google-cloud-vision is not installed. Install dependencies from requirements.txt."
            ) from error
        return vision

    def _get_client(self, vision):
        if self._client is not None:
            return self._client

        try:
            self._client = vision.ImageAnnotatorClient()
        except Exception as error:  # pragma: no cover - credentials/runtime exceptions
            raise OcrProcessingError(
                "Failed to initialize Google Vision client. Set GOOGLE_APPLICATION_CREDENTIALS "
                "to a valid service-account JSON key."
            ) from error

        return self._client

    def _build_language_hints(self, language: str) -> list[str]:
        hints: list[str] = []
        for token in [part.strip().lower() for part in language.split("+") if part.strip()]:
            if token == "eng":
                hints.append("en")
            elif token in {"chi_tra", "chi_tra_vert"}:
                hints.append("zh-TW")
            elif token in {"chi_sim", "chi_sim_vert"}:
                hints.append("zh")
            else:
                hints.append(token)
        return hints

    def _dedupe_lines(self, text: str) -> str:
        lines: list[str] = []
        for raw in text.splitlines():
            stripped = raw.strip()
            if not stripped:
                continue
            if stripped in lines:
                continue
            lines.append(stripped)
        return "\n".join(lines)
