from typing import Protocol

from app.domain.sampled_card_image import SampledCardImage


class FrameSamplerPort(Protocol):
    def sample(self, video_path: str, interval_seconds: float) -> list[SampledCardImage]:
        """Returns sampled card images from selected frames."""
