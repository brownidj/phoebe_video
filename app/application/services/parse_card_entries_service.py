import re

from app.domain.card_entry import CardEntry
from app.domain.ocr_frame_text import OcrFrameText


class ParseCardEntriesService:
    _HANZI_RE = re.compile(r"[\u4e00-\u9fff]+")
    _JYUTPING_RE = re.compile(r"\b[a-z]+[1-6](?:\s+[a-z]+[1-6])*\b", re.IGNORECASE)

    def parse(self, entries: list[OcrFrameText]) -> list[CardEntry]:
        parsed_entries: list[CardEntry] = []
        for entry in entries:
            parsed = self._parse_single(entry)
            if not parsed:
                continue
            parsed_entries.append(parsed)
        return parsed_entries

    def _parse_single(self, entry: OcrFrameText) -> CardEntry | None:
        lines = self._normalize_lines(entry.text)
        if not lines:
            return None

        joined = "\n".join(lines)
        hanzi = self._extract_hanzi(lines, joined)
        jyutping = self._extract_jyutping(lines, joined)
        meaning = self._extract_meaning(lines, joined, hanzi, jyutping)

        if not any([hanzi, jyutping, meaning]):
            return None

        return CardEntry(
            timestamp_seconds=entry.timestamp_seconds,
            jyutping=jyutping,
            hanzi=hanzi,
            meaning=meaning,
            source_text=entry.text,
        )

    def _normalize_lines(self, text: str) -> list[str]:
        cleaned_lines: list[str] = []
        for raw_line in text.splitlines():
            stripped = raw_line.strip()
            if not stripped:
                continue
            cleaned = re.sub(r"[^\w\s\u4e00-\u9fff'’-]", " ", stripped)
            collapsed = " ".join(cleaned.split())
            if collapsed:
                cleaned_lines.append(collapsed)
        return cleaned_lines

    def _extract_hanzi(self, lines: list[str], joined: str) -> str | None:
        for line in lines:
            match = self._HANZI_RE.search(line)
            if match:
                return match.group(0)
        match = self._HANZI_RE.search(joined)
        return match.group(0) if match else None

    def _extract_jyutping(self, lines: list[str], joined: str) -> str | None:
        for line in lines:
            match = self._JYUTPING_RE.search(line.lower())
            if match:
                return match.group(0)
        match = self._JYUTPING_RE.search(joined.lower())
        return match.group(0) if match else None

    def _extract_meaning(
        self,
        lines: list[str],
        joined: str,
        hanzi: str | None,
        jyutping: str | None,
    ) -> str | None:
        for line in lines:
            if self._HANZI_RE.search(line):
                continue
            if self._JYUTPING_RE.search(line.lower()):
                continue
            if re.search(r"[a-zA-Z]{2,}", line):
                return line.lower()

        residual = joined
        if hanzi:
            residual = residual.replace(hanzi, " ")
        if jyutping:
            residual = residual.replace(jyutping, " ")
        residual = re.sub(r"[^a-zA-Z\s]", " ", residual)
        residual = " ".join(residual.split())
        return residual.lower() if residual else None
