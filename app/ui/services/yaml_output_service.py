from pathlib import Path

import yaml

from app.domain.card_entry import CardEntry


class YamlOutputService:
    def write(self, output_path: Path, entries: list[CardEntry]) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [self._to_dict(entry) for entry in entries]
        output_path.write_text(
            yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    def _to_dict(self, entry: CardEntry) -> dict[str, object]:
        return {
            "timestamp_seconds": round(entry.timestamp_seconds, 3),
            "jyutping": entry.jyutping,
            "hanzi": entry.hanzi,
            "meaning": entry.meaning,
            "source_text": entry.source_text,
        }
