from pathlib import Path

from app.domain.ocr_frame_text import OcrFrameText


class OcrOutputService:
    def write(self, output_path: Path, entries: list[OcrFrameText]) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [self._format_entry(entry) for entry in entries]
        output_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    def _format_entry(self, entry: OcrFrameText) -> str:
        total_seconds = int(entry.timestamp_seconds)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return f"[{hours:02d}:{minutes:02d}:{seconds:02d}] {entry.text}"
