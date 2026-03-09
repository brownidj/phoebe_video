from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OcrRequest:
    video_path: Path
    sample_every_seconds: float
    language: str
