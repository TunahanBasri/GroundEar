"""
GroundEar :: Sürüm, Güncelleyici ve Ortak Model Depolama Testi
"""

import os
import sys
import unittest
from pathlib import Path

# Proje src dizinini ekle
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import groundear
from groundear.utils.updater import parse_semver, is_version_newer
from groundear.core.model_manager import (
    get_shared_models_dir,
    get_models_dir,
    get_model_path,
    get_installed_local_models
)
from groundear.cli.run import load_config, _deep_merge_dict


class TestVersioningAndUpdater(unittest.TestCase):

    def test_semver_parsing(self):
        self.assertEqual(parse_semver("v2.0.2"), (2, 0, 2))
        self.assertEqual(parse_semver("2.0.3-beta"), (2, 0, 3))
        self.assertEqual(parse_semver("1.9"), (1, 9, 0))

    def test_version_newer_logic(self):
        self.assertTrue(is_version_newer("1.0.1", "1.0.0"))
        self.assertTrue(is_version_newer("v1.1.0", "v1.0.0"))
        self.assertTrue(is_version_newer("2.0.0", "1.9.9"))
        self.assertFalse(is_version_newer("1.0.0", "1.0.0"))
        self.assertFalse(is_version_newer("0.9.9", "1.0.0"))

    def test_shared_models_dir(self):
        shared_dir = get_shared_models_dir()
        self.assertIsInstance(shared_dir, Path)
        if sys.platform == "win32":
            self.assertTrue("GroundEar" in str(shared_dir))
            self.assertIn("models", str(shared_dir))

    def test_model_path_resolution(self):
        # Var olmayan hayali bir model arandığında bile Path dönmeli
        p = get_model_path("mt", "hayali_model_123")
        self.assertIsInstance(p, Path)

    def test_deep_merge_config(self):
        default = {"audio": {"sample_rate": 48000, "channels": 2}, "ui": {"font_size": 22}}
        user = {"audio": {"sample_rate": 44100}, "custom_key": "test"}

        merged = _deep_merge_dict(default, user)
        self.assertEqual(merged["audio"]["sample_rate"], 44100) # Kullanıcı tercihi korundu
        self.assertEqual(merged["audio"]["channels"], 2)        # Varsayılan eksik anahtar tamamlandı
        self.assertEqual(merged["ui"]["font_size"], 22)        # Varsayılan eksik bölüm tamamlandı
        self.assertEqual(merged["custom_key"], "test")         # Kullanıcı özel anahtarı korundu


if __name__ == "__main__":
    unittest.main()
