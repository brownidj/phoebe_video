from pathlib import Path
import re

from app.domain.ocr_frame_text import OcrFrameText


class CompositeCleanupService:
    _HANZI_RE = re.compile(r"[\u4e00-\u9fff]+")
    _JYUTPING_RE = re.compile(r"\b[a-z]+[1-6](?:\s+[a-z]+[1-6])*\b", re.IGNORECASE)
    _ENGLISH_RE = re.compile(r"[a-zA-Z]{2,}")

    def remove_no_text_composites(
        self,
        composite_dir: Path,
        entries: list[OcrFrameText],
    ) -> None:
        if not composite_dir.exists():
            return

        keep_indices = {
            entry.composite_index
            for entry in entries
            if self._has_meaningful_text(entry.text)
        }

        for composite_file in composite_dir.glob("composite_*.png"):
            index = self._parse_index(composite_file.name)
            if index is None:
                continue
            if index in keep_indices:
                continue
            composite_file.unlink(missing_ok=True)

    def _has_meaningful_text(self, text: str) -> bool:
        normalized = " ".join(text.split())
        if not normalized:
            return False
        return bool(
            self._HANZI_RE.search(normalized)
            or self._JYUTPING_RE.search(normalized.lower())
            or self._ENGLISH_RE.search(normalized)
        )

    def _parse_index(self, filename: str) -> int | None:
        match = re.match(r"composite_(\d+)\.png$", filename)
        if not match:
            return None
        return int(match.group(1))
