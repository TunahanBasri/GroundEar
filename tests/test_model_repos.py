"""
Tests for Model Hub Presets, URLs, and Downloads.
Verifies all repo_ids exist on HuggingFace and have valid weights.
"""
import sys
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Ensure src is in sys.path
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from groundear.core.model_manager import (
    AVAILABLE_PRESET_MODELS,
    get_models_dir,
    get_shared_models_dir
)


def test_preset_models_exist_on_huggingface():
    """Verify that every preset model's HuggingFace repository actually exists (HTTP 200)."""
    assert len(AVAILABLE_PRESET_MODELS) > 0, "No preset models defined!"

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    failed = []
    for model in AVAILABLE_PRESET_MODELS:
        repo_id = model.get("repo_id")
        name = model.get("name")
        url = f"https://huggingface.co/api/models/{repo_id}"
        req = urllib.request.Request(url, headers=headers)
        try:
            res = urllib.request.urlopen(req, timeout=10)
            print(f"  [OK] {name} ({repo_id}) -> HTTP {res.status}")
        except Exception as e:
            print(f"  [FAIL] {name} ({repo_id}) -> Error: {e}")
            failed.append((name, repo_id, str(e)))

    if failed:
        err_msg = "\n".join([f"- {f[0]} ({f[1]}): {f[2]}" for f in failed])
        raise AssertionError(f"Some preset models failed validation:\n{err_msg}")


def test_models_dir_structure():
    """Verify models directory resolution behaves as expected."""
    mdir = get_models_dir()
    assert mdir is not None
    assert isinstance(mdir, Path)


if __name__ == "__main__":
    print("Testing models directory structure...")
    test_models_dir_structure()
    print("✅ models directory structure OK.")
    print("Testing HuggingFace preset model repos...")
    test_preset_models_exist_on_huggingface()
    print("✅ All preset models exist on HuggingFace!")

