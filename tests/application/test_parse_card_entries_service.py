import unittest

from app.application.services.parse_card_entries_service import ParseCardEntriesService
from app.domain.ocr_frame_text import OcrFrameText


class TestParseCardEntriesService(unittest.TestCase):
    def test_parse_extracts_jyutping_hanzi_meaning(self) -> None:
        service = ParseCardEntriesService()
        entries = [
            OcrFrameText(composite_index=0, timestamp_seconds=1.0, slot_index=0, text="sik6\n食\neat"),
        ]

        cards = service.parse(entries)

        self.assertEqual(1, len(cards))
        self.assertEqual("sik6", cards[0].jyutping)
        self.assertEqual("食", cards[0].hanzi)
        self.assertEqual("eat", cards[0].meaning)

    def test_parse_skips_unusable_noise(self) -> None:
        service = ParseCardEntriesService()
        entries = [
            OcrFrameText(composite_index=0, timestamp_seconds=2.0, slot_index=0, text="---\n***\n"),
        ]

        cards = service.parse(entries)

        self.assertEqual([], cards)


if __name__ == "__main__":
    unittest.main()
