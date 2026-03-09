import argparse
from pathlib import Path

from app.application.services.capture_video_service import CaptureVideoService
from app.application.services.enrich_card_entries_service import EnrichCardEntriesService
from app.application.services.extract_card_text_service import ExtractCardTextService
from app.application.services.parse_card_entries_service import ParseCardEntriesService
from app.application.services.select_best_card_entries_service import SelectBestCardEntriesService
from app.domain.errors import (
    DomainValidationError,
    DownloaderExecutionError,
    OcrProcessingError,
    UnsupportedUrlError,
)
from app.domain.ocr_request import OcrRequest
from app.domain.video_capture_request import VideoCaptureRequest
from app.ui.services.cli_effects_service import CliEffectsService
from app.ui.services.composite_cleanup_service import CompositeCleanupService
from app.ui.services.ocr_output_service import OcrOutputService
from app.ui.services.yaml_output_service import YamlOutputService


class CliController:
    def __init__(
        self,
        capture_video_service: CaptureVideoService,
        extract_card_text_service: ExtractCardTextService,
        parse_card_entries_service: ParseCardEntriesService,
        select_best_card_entries_service: SelectBestCardEntriesService,
        enrich_card_entries_service: EnrichCardEntriesService,
        effects_service: CliEffectsService,
        composite_cleanup_service: CompositeCleanupService,
        ocr_output_service: OcrOutputService,
        yaml_output_service: YamlOutputService,
    ) -> None:
        self._capture_video_service = capture_video_service
        self._extract_card_text_service = extract_card_text_service
        self._parse_card_entries_service = parse_card_entries_service
        self._select_best_card_entries_service = select_best_card_entries_service
        self._enrich_card_entries_service = enrich_card_entries_service
        self._effects_service = effects_service
        self._composite_cleanup_service = composite_cleanup_service
        self._ocr_output_service = ocr_output_service
        self._yaml_output_service = yaml_output_service

    def run(self) -> int:
        try:
            args = self._parse_args()
            if args.ocr_video:
                return self._run_ocr(args)
            return self._run_download(args)
        except (KeyboardInterrupt, EOFError) as error:
            self._effects_service.error(f"Input aborted: {error}")
            return 5

    def _run_download(self, args: argparse.Namespace) -> int:
        url = self._resolve_url(args.url)
        if not url:
            self._effects_service.error("Validation error: A URL is required.")
            return 2

        request = VideoCaptureRequest(
            url=url,
            output_dir=Path(args.output_dir).resolve(),
        )

        try:
            request.output_dir.mkdir(parents=True, exist_ok=True)
            output = self._capture_video_service.capture(request)
            self._effects_service.info("Download completed.")
            if output:
                self._effects_service.info(output)
            return 0
        except UnsupportedUrlError as error:
            self._effects_service.error(f"Unsupported URL: {error}")
            return 2
        except DomainValidationError as error:
            self._effects_service.error(f"Validation error: {error}")
            return 2
        except DownloaderExecutionError as error:
            self._effects_service.error(f"Download error: {error}")
            return 3
        except OSError as error:
            self._effects_service.error(f"Filesystem error: {error}")
            return 4

    def _run_ocr(self, args: argparse.Namespace) -> int:
        video_path = Path(args.ocr_video).resolve()
        output_path = Path(args.ocr_output).resolve()
        yaml_output_path = Path(args.ocr_yaml_output).resolve()
        request = OcrRequest(
            video_path=video_path,
            sample_every_seconds=args.ocr_every_seconds,
            language=args.ocr_lang,
        )

        try:
            if not request.video_path.exists():
                raise OSError(f"Video file does not exist: {request.video_path}")

            entries = self._extract_card_text_service.extract(request)
            self._composite_cleanup_service.remove_no_text_composites(
                composite_dir=Path("ocr/composites"),
                entries=entries,
            )
            selected_entries = self._select_best_card_entries_service.select_best(entries)
            cards = self._parse_card_entries_service.parse(selected_entries)
            if args.enrich_jyutping:
                cards = self._enrich_card_entries_service.enrich(cards)
            self._ocr_output_service.write(output_path=output_path, entries=selected_entries)
            self._yaml_output_service.write(output_path=yaml_output_path, entries=cards)
            self._effects_service.info(
                f"OCR completed. Selected {len(selected_entries)} best OCR entries to {output_path} and wrote {len(cards)} cards to {yaml_output_path}"
            )
            return 0
        except DomainValidationError as error:
            self._effects_service.error(f"Validation error: {error}")
            return 2
        except OcrProcessingError as error:
            self._effects_service.error(f"OCR error: {error}")
            return 6
        except OSError as error:
            self._effects_service.error(f"Filesystem error: {error}")
            return 4

    def _parse_args(self) -> argparse.Namespace:
        parser = argparse.ArgumentParser(
            description="Download YouTube videos and extract card text from video files."
        )
        parser.add_argument("url", nargs="?", help="YouTube video URL")
        parser.add_argument(
            "--output-dir",
            default="downloads",
            help="Output directory for the downloaded video (default: downloads)",
        )
        parser.add_argument(
            "--ocr-video",
            help="Path to a local video file for OCR text extraction",
        )
        parser.add_argument(
            "--ocr-every-seconds",
            type=float,
            default=0.25,
            help="Frame sampling interval for OCR in seconds (default: 0.25)",
        )
        parser.add_argument(
            "--ocr-output",
            default="ocr/card_text.txt",
            help="Output path for OCR text results (default: ocr/card_text.txt)",
        )
        parser.add_argument(
            "--ocr-yaml-output",
            default="ocr/cards.yaml",
            help="Output path for structured OCR card YAML (default: ocr/cards.yaml)",
        )
        parser.add_argument(
            "--ocr-lang",
            default="chi_tra+eng",
            help="Tesseract OCR language(s), e.g. chi_tra+eng (default: chi_tra+eng)",
        )
        parser.add_argument(
            "--enrich-jyutping",
            action=argparse.BooleanOptionalAction,
            default=True,
            help="Enable Hanzi-to-Jyutping enrichment when Jyutping is missing (default: enabled)",
        )
        return parser.parse_args()

    def _resolve_url(self, url_arg: str | None) -> str:
        if url_arg:
            return url_arg.strip()

        raw_url = self._effects_service.prompt("YouTube URL: ")
        return raw_url.strip()
