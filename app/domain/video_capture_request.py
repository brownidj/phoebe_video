from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VideoCaptureRequest:
    url: str
    output_dir: Path
