from typing import Protocol


class HanziToJyutpingPort(Protocol):
    def convert(self, hanzi: str) -> str | None:
        """Converts Hanzi to Jyutping when possible."""
