from dataclasses import dataclass


@dataclass(frozen=True)
class CardEntry:
    timestamp_seconds: float
    jyutping: str | None
    hanzi: str | None
    meaning: str | None
    source_text: str
