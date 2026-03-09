import unittest

from app.ui.cli_controller import CliController


class FakeCaptureService:
    def capture(self, request):  # pragma: no cover
        return "ok"


class FakeExtractCardTextService:
    def extract(self, request):  # pragma: no cover
        return []


class FakeEffectsService:
    def __init__(self, prompt_value: str = "") -> None:
        self.prompt_value = prompt_value

    def info(self, message: str) -> None:  # pragma: no cover
        pass

    def error(self, message: str) -> None:  # pragma: no cover
        pass

    def prompt(self, message: str) -> str:
        return self.prompt_value


class FakeCompositeCleanupService:
    def remove_no_text_composites(self, composite_dir, entries):  # pragma: no cover
        pass


class FakeOcrOutputService:
    def write(self, output_path, entries):  # pragma: no cover
        pass


class FakeParseCardEntriesService:
    def parse(self, entries):  # pragma: no cover
        return []


class FakeSelectBestCardEntriesService:
    def select_best(self, entries):  # pragma: no cover
        return entries


class FakeEnrichCardEntriesService:
    def enrich(self, entries):  # pragma: no cover
        return entries


class FakeYamlOutputService:
    def write(self, output_path, entries):  # pragma: no cover
        pass


class TestCliController(unittest.TestCase):
    def test_resolve_url_uses_argument_when_present(self) -> None:
        controller = CliController(
            capture_video_service=FakeCaptureService(),
            extract_card_text_service=FakeExtractCardTextService(),
            parse_card_entries_service=FakeParseCardEntriesService(),
            select_best_card_entries_service=FakeSelectBestCardEntriesService(),
            enrich_card_entries_service=FakeEnrichCardEntriesService(),
            effects_service=FakeEffectsService(""),
            composite_cleanup_service=FakeCompositeCleanupService(),
            ocr_output_service=FakeOcrOutputService(),
            yaml_output_service=FakeYamlOutputService(),
        )
        self.assertEqual(
            "https://youtu.be/abc",
            controller._resolve_url("https://youtu.be/abc"),
        )

    def test_resolve_url_falls_back_to_prompt(self) -> None:
        controller = CliController(
            capture_video_service=FakeCaptureService(),
            extract_card_text_service=FakeExtractCardTextService(),
            parse_card_entries_service=FakeParseCardEntriesService(),
            select_best_card_entries_service=FakeSelectBestCardEntriesService(),
            enrich_card_entries_service=FakeEnrichCardEntriesService(),
            effects_service=FakeEffectsService("https://youtu.be/prompt"),
            composite_cleanup_service=FakeCompositeCleanupService(),
            ocr_output_service=FakeOcrOutputService(),
            yaml_output_service=FakeYamlOutputService(),
        )
        self.assertEqual(
            "https://youtu.be/prompt",
            controller._resolve_url(None),
        )


if __name__ == "__main__":
    unittest.main()
