import io

from PIL import Image
import pytesseract

from app.config.debug_settings import DebugLogger
from app.domain.errors import OcrProcessingError
from app.domain.ocr_language_profile import OcrLanguageRules


class TesseractOcrEngine:
    def __init__(self, debug_logger: DebugLogger) -> None:
        self._debug_logger = debug_logger
        self._language_rules = OcrLanguageRules()

    def extract_text(self, image_bytes: bytes, language: str) -> str:
        try:
            image = Image.open(io.BytesIO(image_bytes))
            profile = self._language_rules.build_profile(language)

            latin_text = ""
            hanzi_text = ""

            if profile.latin_language:
                latin_text = self._extract_pass(
                    image=image,
                    language=profile.latin_language,
                    config="--psm 6",
                )

            if profile.hanzi_language:
                hanzi_text = self._extract_pass(
                    image=image,
                    language=profile.hanzi_language,
                    config="--psm 6",
                )

            merged = self._merge_passes(latin_text, hanzi_text)
            self._debug_logger.log("Ran separate OCR passes for Latin/Hanzi")
            return merged
        except pytesseract.TesseractNotFoundError as error:
            raise OcrProcessingError("Tesseract binary is not installed or not on PATH.") from error
        except (OSError, ValueError) as error:
            raise OcrProcessingError(f"Failed to parse sampled frame image: {error}") from error
        except (RuntimeError, pytesseract.TesseractError) as error:
            raise OcrProcessingError(f"OCR engine runtime error: {error}") from error

    def _extract_pass(self, image: Image.Image, language: str, config: str) -> str:
        return pytesseract.image_to_string(image, lang=language, config=config)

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
