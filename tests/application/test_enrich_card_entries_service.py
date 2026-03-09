import unittest

from app.application.services.enrich_card_entries_service import EnrichCardEntriesService
from app.domain.card_entry import CardEntry


class FakeHanziToJyutping:
    def convert(self, hanzi: str) -> str | None:
        if hanzi == "聖誕禮物":
            return "sing3 daan3 lai5 mat6"
        return None


class TestEnrichCardEntriesService(unittest.TestCase):
    def test_enrich_fills_missing_jyutping(self) -> None:
        service = EnrichCardEntriesService(hanzi_to_jyutping=FakeHanziToJyutping())
        input_entries = [
            CardEntry(
                timestamp_seconds=1.0,
                jyutping=None,
                hanzi="聖誕禮物",
                meaning="christmas gift",
                source_text="聖誕禮物",
            )
        ]

        output_entries = service.enrich(input_entries)

        self.assertEqual("sing3 daan3 lai5 mat6", output_entries[0].jyutping)

    def test_enrich_keeps_existing_jyutping(self) -> None:
        service = EnrichCardEntriesService(hanzi_to_jyutping=FakeHanziToJyutping())
        input_entries = [
            CardEntry(
                timestamp_seconds=1.0,
                jyutping="sing3 daan3",
                hanzi="聖誕",
                meaning="christmas",
                source_text="sing3 daan3\\n聖誕",
            )
        ]

        output_entries = service.enrich(input_entries)

        self.assertEqual("sing3 daan3", output_entries[0].jyutping)


if __name__ == "__main__":
    unittest.main()
