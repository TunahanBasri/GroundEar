"""Unit tests for GroundEar UI localization (i18n) module."""
import unittest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from groundear.ui.i18n import t, set_ui_language, get_ui_language, TRANSLATIONS


class TestI18n(unittest.TestCase):
    def test_i18n_default_language(self):
        set_ui_language("tr")
        self.assertEqual(get_ui_language(), "tr")
        self.assertIn("Temel", t("tab_basic"))
        self.assertIn("Yazı Boyutu", t("font_size"))

    def test_i18n_english_switch(self):
        set_ui_language("en")
        self.assertEqual(get_ui_language(), "en")
        self.assertEqual(t("tab_basic"), "General")
        self.assertEqual(t("font_size"), "Font Size")
        self.assertEqual(t("status_ready"), "●  Ready")

    def test_i18n_keys_symmetry(self):
        """Ensure both Turkish and English translation dictionaries have matching keys."""
        tr_keys = set(TRANSLATIONS["tr"].keys())
        en_keys = set(TRANSLATIONS["en"].keys())
        missing_in_en = tr_keys - en_keys
        missing_in_tr = en_keys - tr_keys
        self.assertFalse(missing_in_en, f"Missing keys in English: {missing_in_en}")
        self.assertFalse(missing_in_tr, f"Missing keys in Turkish: {missing_in_tr}")

    def test_i18n_fallback_key(self):
        set_ui_language("tr")
        self.assertEqual(t("non_existent_key_xyz", default="Fallback"), "Fallback")

    def test_i18n_formatting(self):
        set_ui_language("en")
        formatted = t("wizard_status_deps_missing", pkgs="sherpa_onnx")
        self.assertIn("sherpa_onnx", formatted)
        self.assertIn("Missing Packages", formatted)

    def test_detect_system_language(self):
        from groundear.ui.i18n import detect_system_language
        lang = detect_system_language()
        self.assertIn(lang, ["en", "tr"])


if __name__ == "__main__":
    unittest.main()
