import subprocess
import sys
import os

from app.config.debug_settings import DebugLogger
from app.domain.errors import DownloaderExecutionError
from app.domain.video_capture_request import VideoCaptureRequest


class YtDlpVideoDownloader:
    def __init__(self, debug_logger: DebugLogger) -> None:
        self._debug_logger = debug_logger

    def download(self, request: VideoCaptureRequest) -> str:
        command = [
            sys.executable,
            "-m",
            "yt_dlp",
            "-f",
            "bv*+ba/b",
            "--merge-output-format",
            "mp4",
            "-o",
            str(request.output_dir / "%(title)s.%(ext)s"),
            request.url,
        ]
        env = os.environ.copy()
        certifi_path = self._resolve_certifi_path()
        if certifi_path:
            env["SSL_CERT_FILE"] = certifi_path

        try:
            self._debug_logger.log(f"Executing: {' '.join(command)}")
            completed = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                env=env,
            )
            return completed.stdout.strip()
        except FileNotFoundError as error:
            raise DownloaderExecutionError(
                "yt-dlp is not installed or not on PATH."
            ) from error
        except subprocess.CalledProcessError as error:
            stderr = error.stderr.strip() if error.stderr else "Unknown downloader error"
            raise DownloaderExecutionError(f"Downloader failed: {stderr}") from error

    def _resolve_certifi_path(self) -> str | None:
        try:
            import certifi
        except ModuleNotFoundError:
            return None
        return certifi.where()
