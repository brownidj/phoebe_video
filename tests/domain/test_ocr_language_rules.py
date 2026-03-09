import unittest

from app.domain.ocr_language_profile import OcrLanguageRules


class TestOcrLanguageRules(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = OcrLanguageRules()

    def test_build_profile_with_chinese_and_english(self) -> None:
        profile = self.rules.build_profile("chi_tra+eng")
        self.assertEqual("eng", profile.latin_language)
        self.assertEqual("chi_tra", profile.hanzi_language)

    def test_build_profile_with_english_only(self) -> None:
        profile = self.rules.build_profile("eng")
        self.assertEqual("eng", profile.latin_language)
        self.assertIsNone(profile.hanzi_language)


if __name__ == "__main__":
    unittest.main()
