from app.config.debug_settings import DebugLogger


class PyCantoneseHanziToJyutping:
    def __init__(self, debug_logger: DebugLogger) -> None:
        self._debug_logger = debug_logger

    def convert(self, hanzi: str) -> str | None:
        if not hanzi:
            return None

        try:
            import pycantonese
        except ModuleNotFoundError:
            self._debug_logger.log("pycantonese is not installed; skipping Jyutping enrichment")
            return None

        try:
            readings = pycantonese.characters_to_jyutping(hanzi)
            syllables = [reading[1] for reading in readings if len(reading) > 1 and reading[1]]
            return " ".join(syllables) if syllables else None
        except (TypeError, ValueError):
            self._debug_logger.log("pycantonese returned unexpected reading structure")
            return None
