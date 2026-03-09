import tempfile
import unittest
from pathlib import Path

from app.domain.ocr_frame_text import OcrFrameText
from app.ui.services.composite_cleanup_service import CompositeCleanupService


class TestCompositeCleanupService(unittest.TestCase):
    def test_removes_composites_without_meaningful_text(self) -> None:
        service = CompositeCleanupService()
        with tempfile.TemporaryDirectory() as temp_dir:
            composite_dir = Path(temp_dir)
            keep_file = composite_dir / "composite_0001.png"
            drop_file = composite_dir / "composite_0002.png"
            keep_file.write_bytes(b"x")
            drop_file.write_bytes(b"x")

            entries = [
                OcrFrameText(
                    composite_index=1,
                    timestamp_seconds=1.0,
                    slot_index=0,
                    text="yee1\\n衣\\nclothes",
                ),
                OcrFrameText(
                    composite_index=2,
                    timestamp_seconds=2.0,
                    slot_index=0,
                    text="###",
                ),
            ]

            service.remove_no_text_composites(composite_dir, entries)

            self.assertTrue(keep_file.exists())
            self.assertFalse(drop_file.exists())


if __name__ == "__main__":
    unittest.main()
