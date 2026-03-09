import io

import cv2
import numpy as np
from PIL import Image

from app.config.debug_settings import DebugLogger
from app.domain.errors import OcrProcessingError
from app.domain.ocr_language_profile import OcrLanguageRules


class PaddleOcrEngine:
    def __init__(self, debug_logger: DebugLogger) -> None:
        self._debug_logger = debug_logger
        self._language_rules = OcrLanguageRules()
        self._engine_by_language: dict[str, object] = {}

    def extract_text(self, image_bytes: bytes, language: str) -> str:
        try:
            image_array = self._bytes_to_array(image_bytes)
            profile = self._language_rules.build_profile(language)

            latin_text = ""
            hanzi_text = ""

            if profile.latin_language:
                latin_text = self._extract_pass(image_array, profile.latin_language)

            if profile.hanzi_language:
                hanzi_text = self._extract_pass(image_array, profile.hanzi_language)

            merged = self._merge_passes(latin_text, hanzi_text)
            self._debug_logger.log("Ran separate PaddleOCR passes for Latin/Hanzi")
            return merged
        except OcrProcessingError:
            raise
        except (RuntimeError, ValueError, TypeError) as error:
            raise OcrProcessingError(f"OCR engine runtime error: {error}") from error

    def _extract_pass(self, image_array: np.ndarray, language: str) -> str:
        paddle_language = self._map_language(language)
        engine = self._get_engine(paddle_language)
        result = engine.ocr(image_array, cls=True)
        return self._flatten_result_text(result)

    def _get_engine(self, language: str):
        existing = self._engine_by_language.get(language)
        if existing is not None:
            return existing

        try:
            from paddleocr import PaddleOCR
        except ModuleNotFoundError as error:
            raise OcrProcessingError("paddleocr is not installed. Install dependencies from requirements.txt.") from error

        try:
            engine = PaddleOCR(use_angle_cls=True, lang=language)
        except Exception as error:  # pragma: no cover - third-party init errors
            if "No module named 'paddle'" in str(error):
                raise OcrProcessingError(
                    "PaddleOCR requires paddlepaddle, which is unavailable in this Python runtime. "
                    "Use Python 3.10-3.12 and install paddlepaddle."
                ) from error
            raise OcrProcessingError(f"Failed to initialize PaddleOCR for language '{language}': {error}") from error

        self._engine_by_language[language] = engine
        return engine

    def _bytes_to_array(self, image_bytes: bytes) -> np.ndarray:
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except (OSError, ValueError) as error:
            raise OcrProcessingError(f"Failed to parse sampled frame image: {error}") from error

        array = np.array(image)
        return cv2.cvtColor(array, cv2.COLOR_RGB2BGR)

    def _flatten_result_text(self, result) -> str:
        lines: list[str] = []
        if not result:
            return ""

        for block in result:
            if not isinstance(block, list):
                continue
            for item in block:
                text = self._extract_text_from_item(item)
                if not text:
                    continue
                if text in lines:
                    continue
                lines.append(text)

        return "\n".join(lines)

    def _extract_text_from_item(self, item) -> str:
        if not isinstance(item, (list, tuple)) or len(item) < 2:
            return ""

        text_part = item[1]
        if isinstance(text_part, (list, tuple)) and text_part:
            candidate = text_part[0]
            if isinstance(candidate, str):
                return candidate.strip()

        if isinstance(text_part, str):
            return text_part.strip()

        return ""

    def _map_language(self, language: str) -> str:
        normalized = language.strip().lower()
        if normalized in {"eng", "en"}:
            return "en"
        if normalized.startswith("chi"):
            return "ch"
        return normalized

    def _merge_passes(self, latin_text: str, hanzi_text: str) -> str:
        lines: list[str] = []
        for raw in (latin_text + "\n" + hanzi_text).splitlines():
            stripped = raw.strip()
            if not stripped:
                continue
            if stripped in lines:
                continue
            lines.append(stripped)
        return "\n".join(lines)
