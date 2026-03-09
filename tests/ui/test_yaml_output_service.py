import tempfile
import unittest
from pathlib import Path

from app.domain.card_entry import CardEntry
from app.ui.services.yaml_output_service import YamlOutputService


class TestYamlOutputService(unittest.TestCase):
    def test_write_emits_yaml(self) -> None:
        service = YamlOutputService()
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "cards.yaml"
            entries = [
                CardEntry(
                    timestamp_seconds=1.234,
                    jyutping="sik6",
                    hanzi="食",
                    meaning="eat",
                    source_text="sik6\\n食\\neat",
                )
            ]

            service.write(output_path=output_path, entries=entries)
            content = output_path.read_text(encoding="utf-8")

            self.assertIn("jyutping: sik6", content)
            self.assertIn("hanzi: 食", content)
            self.assertIn("meaning: eat", content)


if __name__ == "__main__":
    unittest.main()
