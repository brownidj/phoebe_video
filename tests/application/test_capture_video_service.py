import unittest
from pathlib import Path

from app.application.services.capture_video_service import CaptureVideoService
from app.domain.video_capture_request import VideoCaptureRequest
from app.domain.youtube_url_rules import YouTubeUrlRules


class FakeDownloader:
    def __init__(self) -> None:
        self.calls = []

    def download(self, request: VideoCaptureRequest) -> str:
        self.calls.append(request)
        return "ok"


class TestCaptureVideoService(unittest.TestCase):
    def test_delegates_to_downloader_when_url_is_valid(self) -> None:
        downloader = FakeDownloader()
        service = CaptureVideoService(url_rules=YouTubeUrlRules(), downloader=downloader)
        request = VideoCaptureRequest(
            url="https://youtu.be/abc123",
            output_dir=Path("downloads"),
        )

        result = service.capture(request)

        self.assertEqual("ok", result)
        self.assertEqual(1, len(downloader.calls))


if __name__ == "__main__":
    unittest.main()
