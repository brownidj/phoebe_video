from app.application.ports.hanzi_to_jyutping_port import HanziToJyutpingPort
from app.domain.card_entry import CardEntry


class EnrichCardEntriesService:
    def __init__(self, hanzi_to_jyutping: HanziToJyutpingPort) -> None:
        self._hanzi_to_jyutping = hanzi_to_jyutping

    def enrich(self, entries: list[CardEntry]) -> list[CardEntry]:
        enriched: list[CardEntry] = []
        for entry in entries:
            if entry.jyutping or not entry.hanzi:
                enriched.append(entry)
                continue

            generated = self._hanzi_to_jyutping.convert(entry.hanzi)
            enriched.append(
                CardEntry(
                    timestamp_seconds=entry.timestamp_seconds,
                    jyutping=generated,
                    hanzi=entry.hanzi,
                    meaning=entry.meaning,
                    source_text=entry.source_text,
                )
            )

        return enriched
