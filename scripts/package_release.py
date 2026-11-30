"""GroundEar kaynak dağıtım paketleyicisi.

Model ağırlıklarını, yerel logları ve üretilmiş dosyaları dışarıda bırakır.
Paketin çalışması için gereken kaynak dosyaları ada göre değil, yalnızca proje
kökündeki açık yollarla filtreler. Bu sayede bir bağımlılığın
``transformers/models`` gibi kendi kaynak klasörü yanlışlıkla atılmaz.
"""

from __future__ import annotations

import os
import sys
import tempfile
import zipfile
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
RELEASE_DIR = ROOT_DIR / "releases"
OUTPUT_ZIP = RELEASE_DIR / "GroundEar-v1.0.0.zip"
ARCHIVE_ROOT = "GroundEar-v1.0.0"

INCLUDED_DIRS = ("src", "scripts", "tests", "docs")
INCLUDED_FILES = (
    "config.yaml", "requirements.txt", "requirements_linux.txt", "pyproject.toml",
    "README.md", "README_LINUX.md", "run_windows.bat", "run_windows.ps1",
    "GroundEar.bat", "run_linux.sh", "run_linux.fish", "kur_linux.sh", ".gitignore",
)

import subprocess

EXCLUDED_DIRS = {"__pycache__", "models", "logs", ".git", ".venv", "venv"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".log", ".zip"}
REQUIRED_ARCHIVE_FILES = {
    f"{ARCHIVE_ROOT}/src/main.py", f"{ARCHIVE_ROOT}/config.yaml",
    f"{ARCHIVE_ROOT}/requirements.txt", f"{ARCHIVE_ROOT}/GroundEar.bat",
}


def _get_tracked_files() -> set[str] | None:
    try:
        res = subprocess.run(
            ["git", "ls-files"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        files = {line.strip() for line in res.stdout.splitlines() if line.strip()}
        return files if files else None
    except Exception:
        return None


TRACKED_FILES = _get_tracked_files()


def should_exclude(rel_path: Path) -> bool:
    """Üretilmiş dosyaları ve git tarafından takip edilmeyen yerel dosyaları dışlar."""
    if rel_path.suffix.lower() in EXCLUDED_SUFFIXES or any(part in EXCLUDED_DIRS for part in rel_path.parts):
        return True
    if TRACKED_FILES is not None:
        return rel_path.as_posix() not in TRACKED_FILES
    return False


def add_file(zip_file: zipfile.ZipFile, path: Path) -> int:
    zip_file.write(path, f"{ARCHIVE_ROOT}/{path.relative_to(ROOT_DIR).as_posix()}")
    return path.stat().st_size


def validate_release(path: Path) -> tuple[int, int]:
    """Bütünlüğü, gerekli başlatıcıları ve model/log filtresini denetler."""
    with zipfile.ZipFile(path) as zip_file:
        bad_member = zip_file.testzip()
        if bad_member:
            raise RuntimeError(f"ZIP bütünlük hatası: {bad_member}")
        members = set(zip_file.namelist())
        missing = sorted(REQUIRED_ARCHIVE_FILES - members)
        if missing:
            raise RuntimeError("Zorunlu dosyalar pakette yok: " + ", ".join(missing))
        leaked = sorted(
            name for name in members
            if name.startswith((f"{ARCHIVE_ROOT}/models/", f"{ARCHIVE_ROOT}/logs/"))
            and not name.endswith("models/README.txt")
        )
        if leaked:
            raise RuntimeError("Model veya log dosyası pakete sızdı: " + ", ".join(leaked[:5]))
        return len(members), sum(info.file_size for info in zip_file.infolist())


def create_release_zip() -> Path:
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    temp_handle = tempfile.NamedTemporaryFile(
        prefix="GroundEar-v1.0-", suffix=".zip", dir=RELEASE_DIR, delete=False
    )
    temp_path = Path(temp_handle.name)
    temp_handle.close()
    try:
        with zipfile.ZipFile(temp_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zip_file:
            for filename in INCLUDED_FILES:
                file_path = ROOT_DIR / filename
                if file_path.is_file():
                    add_file(zip_file, file_path)
            for directory in INCLUDED_DIRS:
                directory_path = ROOT_DIR / directory
                if not directory_path.is_dir():
                    continue
                for root, dirs, files in os.walk(directory_path):
                    dirs[:] = [name for name in dirs if name != "__pycache__"]
                    for filename in files:
                        file_path = Path(root) / filename
                        if not should_exclude(file_path.relative_to(ROOT_DIR)):
                            add_file(zip_file, file_path)
            zip_file.writestr(
                f"{ARCHIVE_ROOT}/models/README.txt",
                "Model ağırlıkları bu kaynak paketine dahil değildir.\n",
            )
        count, raw_bytes = validate_release(temp_path)
        temp_path.replace(OUTPUT_ZIP)
        print(f"Paket hazır: {OUTPUT_ZIP}")
        print(f"Dosya sayısı: {count}; ham boyut: {raw_bytes / 1024 / 1024:.2f} MB")
        return OUTPUT_ZIP
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    try:
        create_release_zip()
    except Exception as error:
        print(f"[HATA] Release paketi oluşturulamadı: {error}", file=sys.stderr)
        raise SystemExit(1)
