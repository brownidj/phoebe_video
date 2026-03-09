from dataclasses import dataclass
import os


@dataclass(frozen=True)
class DebugSettings:
    enabled: bool

    @classmethod
    def from_env(cls) -> "DebugSettings":
        raw_value = os.getenv("PHOEBE_DEBUG", "0").strip().lower()
        return cls(enabled=raw_value in {"1", "true", "yes", "on"})


class DebugLogger:
    def __init__(self, settings: DebugSettings) -> None:
        self._settings = settings

    def log(self, message: str) -> None:
        if self._settings.enabled:
            print(f"[debug] {message}")

    def is_enabled(self) -> bool:
        return self._settings.enabled
