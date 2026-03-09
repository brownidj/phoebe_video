import re

from app.domain.ocr_frame_text import OcrFrameText


class SelectBestCardEntriesService:
    _HANZI_RE = re.compile(r"[\u4e00-\u9fff]+")
    _JYUTPING_RE = re.compile(r"\b[a-z]+[1-6](?:\s+[a-z]+[1-6])*\b", re.IGNORECASE)
    _ENGLISH_RE = re.compile(r"[a-zA-Z]{2,}")

    def select_best(self, entries: list[OcrFrameText]) -> list[OcrFrameText]:
        best_by_slot: dict[int, tuple[float, OcrFrameText]] = {}

        for entry in entries:
            score = self._score(entry.text)
            existing = best_by_slot.get(entry.slot_index)
            if existing is None or score > existing[0]:
                best_by_slot[entry.slot_index] = (score, entry)

        ordered = sorted(best_by_slot.items(), key=lambda item: item[0])
        return [item[1][1] for item in ordered]

    def _score(self, text: str) -> float:
        normalized = " ".join(text.split())
        if not normalized:
            return -1.0

        hanzi_match = self._HANZI_RE.search(normalized)
        jyutping_match = self._JYUTPING_RE.search(normalized.lower())
        english_match = self._ENGLISH_RE.search(normalized)

        hanzi_bonus = 3.0 if hanzi_match else 0.0
        jyutping_bonus = 3.0 if jyutping_match else 0.0
        english_bonus = 2.0 if english_match else 0.0
        triad_bonus = 2.5 if hanzi_match and jyutping_match and english_match else 0.0

        alnum_count = sum(1 for char in normalized if char.isalnum())
        quality_ratio = alnum_count / max(1, len(normalized))
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        line_count = len(lines)
        line_bonus = 1.5 if 2 <= line_count <= 8 else 0.0
        noise_penalty = 0.0 if line_count <= 10 else min(3.0, (line_count - 10) * 0.25)
        length_penalty = 0.0 if len(normalized) <= 80 else min(3.0, (len(normalized) - 80) / 40.0)

        return (
            hanzi_bonus
            + jyutping_bonus
            + english_bonus
            + triad_bonus
            + quality_ratio
            + line_bonus
            - noise_penalty
            - length_penalty
        )
