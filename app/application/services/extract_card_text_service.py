from app.application.ports.frame_sampler_port import FrameSamplerPort
from app.application.ports.ocr_engine_port import OcrEnginePort
from app.domain.errors import DomainValidationError
from app.domain.ocr_frame_text import OcrFrameText
from app.domain.ocr_request import OcrRequest


class ExtractCardTextService:
    def __init__(
        self,
        frame_sampler: FrameSamplerPort,
        ocr_engine: OcrEnginePort,
    ) -> None:
        self._frame_sampler = frame_sampler
        self._ocr_engine = ocr_engine

    def extract(self, request: OcrRequest) -> list[OcrFrameText]:
        self._validate(request)
        frames = self._frame_sampler.sample(
            video_path=str(request.video_path),
            interval_seconds=request.sample_every_seconds,
        )

        results: list[OcrFrameText] = []
        last_text_by_slot: dict[int, str] = {}
        for frame in frames:
            text = self._ocr_engine.extract_text(frame.image_bytes, request.language).strip()
            if not text:
                continue

            # Suppress immediate duplicates to reduce noisy OCR output.
            if text == last_text_by_slot.get(frame.slot_index, ""):
                continue

            results.append(
                OcrFrameText(
                    composite_index=frame.composite_index,
                    timestamp_seconds=frame.timestamp_seconds,
                    slot_index=frame.slot_index,
                    text=text,
                )
            )
            last_text_by_slot[frame.slot_index] = text

        return results

    def _validate(self, request: OcrRequest) -> None:
        if request.sample_every_seconds <= 0:
            raise DomainValidationError("OCR sample interval must be greater than 0.")
        if not request.language.strip():
            raise DomainValidationError("OCR language must not be empty.")
