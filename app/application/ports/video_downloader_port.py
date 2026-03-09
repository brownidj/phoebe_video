from typing import Protocol

from app.domain.video_capture_request import VideoCaptureRequest


class VideoDownloaderPort(Protocol):
    def download(self, request: VideoCaptureRequest) -> str:
        """Downloads video and returns downloader output."""
