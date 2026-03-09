from dataclasses import dataclass


@dataclass(frozen=True)
class OcrFrameText:
    composite_index: int
    timestamp_seconds: float
    slot_index: int
    text: str
