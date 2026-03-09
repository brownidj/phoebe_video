from dataclasses import dataclass


@dataclass(frozen=True)
class OcrLanguageProfile:
    latin_language: str | None
    hanzi_language: str | None


class OcrLanguageRules:
    def build_profile(self, language: str) -> OcrLanguageProfile:
        tokens = [part.strip() for part in language.split("+") if part.strip()]
        lower_tokens = [token.lower() for token in tokens]

        hanzi_language = None
        for token in lower_tokens:
            if token.startswith("chi"):
                hanzi_language = token
                break

        latin_language = None
        if "eng" in lower_tokens:
            latin_language = "eng"
        else:
            for token in lower_tokens:
                if not token.startswith("chi"):
                    latin_language = token
                    break

        if not latin_language and not hanzi_language and tokens:
            latin_language = lower_tokens[0]

        return OcrLanguageProfile(
            latin_language=latin_language,
            hanzi_language=hanzi_language,
        )
