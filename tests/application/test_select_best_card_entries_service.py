import unittest

from app.application.services.select_best_card_entries_service import SelectBestCardEntriesService
from app.domain.ocr_frame_text import OcrFrameText


class TestSelectBestCardEntriesService(unittest.TestCase):
    def test_selects_best_entry_per_slot(self) -> None:
        service = SelectBestCardEntriesService()
        entries = [
            OcrFrameText(composite_index=0, timestamp_seconds=0.0, slot_index=0, text="noise"),
            OcrFrameText(composite_index=1, timestamp_seconds=1.0, slot_index=0, text="yee1\\n衣\\nclothes"),
            OcrFrameText(composite_index=2, timestamp_seconds=1.0, slot_index=1, text="bow3\\n布\\ncloth"),
            OcrFrameText(composite_index=3, timestamp_seconds=2.0, slot_index=1, text="blur"),
        ]

        selected = service.select_best(entries)

        self.assertEqual(2, len(selected))
        self.assertEqual(0, selected[0].slot_index)
        self.assertIn("yee1", selected[0].text)
        self.assertEqual(1, selected[1].slot_index)
        self.assertIn("bow3", selected[1].text)


if __name__ == "__main__":
    unittest.main()
