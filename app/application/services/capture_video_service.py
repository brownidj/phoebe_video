from app.application.ports.video_downloader_port import VideoDownloaderPort
from app.domain.video_capture_request import VideoCaptureRequest
from app.domain.youtube_url_rules import YouTubeUrlRules


class CaptureVideoService:
    def __init__(
        self,
        url_rules: YouTubeUrlRules,
        downloader: VideoDownloaderPort,
    ) -> None:
        self._url_rules = url_rules
        self._downloader = downloader

    def capture(self, request: VideoCaptureRequest) -> str:
        self._url_rules.validate(request.url)
        return self._downloader.download(request)
