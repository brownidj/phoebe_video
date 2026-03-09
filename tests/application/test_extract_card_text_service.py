import unittest
from pathlib import Path

from app.application.services.extract_card_text_service import ExtractCardTextService
from app.domain.errors import DomainValidationError
from app.domain.ocr_request import OcrRequest
from app.domain.sampled_card_image import SampledCardImage


class FakeFrameSampler:
    def sample(self, video_path: str, interval_seconds: float) -> list[SampledCardImage]:
        return [
            SampledCardImage(composite_index=0, timestamp_seconds=0.0, slot_index=0, image_bytes=b"frame-a"),
            SampledCardImage(composite_index=1, timestamp_seconds=1.0, slot_index=0, image_bytes=b"frame-b"),
            SampledCardImage(composite_index=2, timestamp_seconds=2.0, slot_index=1, image_bytes=b"frame-c"),
        ]


class FakeOcrEngine:
    def __init__(self) -> None:
        self._mapping = {
            b"frame-a": "HELLO",
            b"frame-b": "HELLO",
            b"frame-c": "WORLD",
        }

    def extract_text(self, image_bytes: bytes, language: str) -> str:
        if language == "":
            return ""
        return self._mapping.get(image_bytes, "")


class TestExtractCardTextService(unittest.TestCase):
    def test_extract_deduplicates_adjacent_text_per_slot(self) -> None:
        service = ExtractCardTextService(
            frame_sampler=FakeFrameSampler(),
            ocr_engine=FakeOcrEngine(),
        )
        request = OcrRequest(
            video_path=Path("video.mp4"),
            sample_every_seconds=1.0,
            language="chi_tra+eng",
        )

        results = service.extract(request)

        self.assertEqual(2, len(results))
        self.assertEqual(0, results[0].slot_index)
        self.assertEqual("HELLO", results[0].text)
        self.assertEqual(1, results[1].slot_index)
        self.assertEqual("WORLD", results[1].text)

    def test_extract_rejects_invalid_interval(self) -> None:
        service = ExtractCardTextService(
            frame_sampler=FakeFrameSampler(),
            ocr_engine=FakeOcrEngine(),
        )
        request = OcrRequest(
            video_path=Path("video.mp4"),
            sample_every_seconds=0,
            language="chi_tra+eng",
        )

        with self.assertRaises(DomainValidationError):
            service.extract(request)

    def test_extract_rejects_empty_language(self) -> None:
        service = ExtractCardTextService(
            frame_sampler=FakeFrameSampler(),
            ocr_engine=FakeOcrEngine(),
        )
        request = OcrRequest(
            video_path=Path("video.mp4"),
            sample_every_seconds=1.0,
            language="",
        )

        with self.assertRaises(DomainValidationError):
            service.extract(request)


if __name__ == "__main__":
    unittest.main()
