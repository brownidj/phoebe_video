from app.application.services.capture_video_service import CaptureVideoService
from app.application.services.enrich_card_entries_service import EnrichCardEntriesService
from app.application.services.extract_card_text_service import ExtractCardTextService
from app.application.services.parse_card_entries_service import ParseCardEntriesService
from app.application.services.select_best_card_entries_service import SelectBestCardEntriesService
from app.config.debug_settings import DebugLogger, DebugSettings
from app.domain.youtube_url_rules import YouTubeUrlRules
from app.infrastructure.google_vision_ocr_engine import GoogleVisionOcrEngine
from app.infrastructure.opencv_frame_sampler import OpenCvFrameSampler
from app.infrastructure.pycantonese_hanzi_to_jyutping import PyCantoneseHanziToJyutping
from app.infrastructure.yt_dlp_video_downloader import YtDlpVideoDownloader
from app.ui.cli_controller import CliController
from app.ui.services.cli_effects_service import CliEffectsService
from app.ui.services.composite_cleanup_service import CompositeCleanupService
from app.ui.services.ocr_output_service import OcrOutputService
from app.ui.services.yaml_output_service import YamlOutputService


def build_controller() -> CliController:
    debug_settings = DebugSettings.from_env()
    debug_logger = DebugLogger(debug_settings)

    url_rules = YouTubeUrlRules()
    downloader = YtDlpVideoDownloader(debug_logger)
    capture_video_service = CaptureVideoService(url_rules=url_rules, downloader=downloader)

    frame_sampler = OpenCvFrameSampler(debug_logger)
    ocr_engine = GoogleVisionOcrEngine(debug_logger)
    extract_card_text_service = ExtractCardTextService(
        frame_sampler=frame_sampler,
        ocr_engine=ocr_engine,
    )
    parse_card_entries_service = ParseCardEntriesService()
    select_best_card_entries_service = SelectBestCardEntriesService()
    hanzi_to_jyutping = PyCantoneseHanziToJyutping(debug_logger)
    enrich_card_entries_service = EnrichCardEntriesService(hanzi_to_jyutping=hanzi_to_jyutping)

    effects_service = CliEffectsService()
    composite_cleanup_service = CompositeCleanupService()
    ocr_output_service = OcrOutputService()
    yaml_output_service = YamlOutputService()

    return CliController(
        capture_video_service=capture_video_service,
        extract_card_text_service=extract_card_text_service,
        parse_card_entries_service=parse_card_entries_service,
        select_best_card_entries_service=select_best_card_entries_service,
        enrich_card_entries_service=enrich_card_entries_service,
        effects_service=effects_service,
        composite_cleanup_service=composite_cleanup_service,
        ocr_output_service=ocr_output_service,
        yaml_output_service=yaml_output_service,
    )


def main() -> int:
    controller = build_controller()
    return controller.run()


if __name__ == "__main__":
    raise SystemExit(main())
