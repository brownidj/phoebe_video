from dataclasses import dataclass


@dataclass(frozen=True)
class SampledCardImage:
    composite_index: int
    timestamp_seconds: float
    slot_index: int
    image_bytes: bytes
