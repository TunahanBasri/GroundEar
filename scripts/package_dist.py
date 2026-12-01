"""Model içermeyen Windows ve Linux dağıtım arşivleri üretir.

Windows arşivi mevcut PyInstaller çıktısı ``dist/GroundEar`` klasöründen
üretilir. Linux arşivi ise Linux üzerinde kurulum için kaynak/başlatıcı paketi
üretir; Windows'tan Linux ikili dosyası derlenmez.
"""

from __future__ import annotations

import argparse
import os
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT / "dist" / "archives"
import subprocess

SKIP_DIRS = {"models", "logs", "__pycache__", ".cache", ".git", ".venv", "venv"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".log", ".zip", ".tmp", ".lock"}
LINUX_FILES = (
    "src", "config.yaml", "requirements.txt", "pyproject.toml",
    "app_icon.ico", "README.md", "GroundEar.sh", "LICENSE",
)


def _get_tracked_files() -> set[str] | None:
    """Git deposu mevcutsa yalnızca takip edilen (tracked) dosyaları döndürür."""
    try:
        res = subprocess.run(
            ["git", "ls-files"],
            cwd=ROOT,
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


def should_skip(relative: Path, root_rel: Path | None = None) -> bool:
    """Üretilmiş önbellekleri ve takip edilmeyen yerel dosyaları dışlar."""
    if any(part in SKIP_DIRS for part in relative.parts) or relative.suffix.lower() in SKIP_SUFFIXES:
        return True
    if TRACKED_FILES is not None and root_rel is not None:
        return root_rel.as_posix() not in TRACKED_FILES
    return False


def write_file(archive: zipfile.ZipFile, file_path: Path, arcname: str) -> None:
    """Dosyayı zip'e yazar; .sh ve ikililere Unix 755 çalıştırma yetkisi verir."""
    is_executable = file_path.suffix.lower() in {".sh", ".exe", ".bat"}
    zinfo = zipfile.ZipInfo.from_file(file_path, arcname)
    if is_executable:
        zinfo.external_attr = (0o755 << 16) | (zinfo.external_attr & 0xFFFF)
    else:
        zinfo.external_attr = (0o644 << 16) | (zinfo.external_attr & 0xFFFF)
    with open(file_path, "rb") as f:
        data = f.read()
    if file_path.suffix.lower() in {".sh", ".fish"}:
        data = data.replace(b"\r\n", b"\n")
    archive.writestr(zinfo, data, compress_type=zipfile.ZIP_DEFLATED)


def add_tree(archive: zipfile.ZipFile, source: Path, prefix: str) -> None:
    for directory, dirs, files in os.walk(source):
        current = Path(directory)
        rel_dir = current.relative_to(source)
        dirs[:] = [name for name in dirs if not should_skip(rel_dir / name)]
        for name in files:
            file_path = current / name
            relative = rel_dir / name
            root_rel = file_path.relative_to(ROOT)
            if not should_skip(relative, root_rel=root_rel):
                write_file(archive, file_path, f"{prefix}/{relative.as_posix()}")


def build_archive(name: str, populate, required: set[str]) -> Path:
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    output = ARCHIVE_DIR / name
    with tempfile.NamedTemporaryFile(dir=ARCHIVE_DIR, suffix=".zip", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            populate(archive)
        with zipfile.ZipFile(temporary) as archive:
            bad = archive.testzip()
            if bad:
                raise RuntimeError(f"ZIP bütünlük hatası: {bad}")
            names = set(archive.namelist())
            missing = required - names
            if missing:
                raise RuntimeError("Zorunlu dosya eksik: " + ", ".join(sorted(missing)))
            # Yalnızca paket kökündeki modeller/loglar yasaktır. Örneğin
            # _internal/transformers/models Python bağımlılığının kaynak kodudur.
            leaked = [
                item for item in names
                if len(Path(item).parts) > 1 and Path(item).parts[1] in {"models", "logs"}
            ]
            if leaked:
                raise RuntimeError("Model veya log dosyası pakete sızdı: " + leaked[0])
        temporary.replace(output)
        print(f"Hazır: {output}")
        return output
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


WINDOWS_FILES = (
    "src", "config.yaml", "requirements.txt", "GroundEar.bat",
    "app_icon.ico", "README.md", "LICENSE",
)


import sys

if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

try:
    import groundear
    APP_VERSION = groundear.__version__
except Exception:
    APP_VERSION = "1.1.0"


def package_windows() -> Path:
    """v2 Bootstrapper tabanlı ultra hafif (~12 MB) Windows son kullanıcı paketi üretir."""
    exe_path = ROOT / "GroundEar.exe"
    if not exe_path.is_file():
        exe_path = ROOT / "dist" / "GroundEar.exe"
    if not exe_path.is_file():
        raise RuntimeError("Uygulama EXE'si bulunamadı!")

    prefix = f"GroundEar-v{APP_VERSION}-Windows"
    def populate(archive: zipfile.ZipFile) -> None:
        archive.write(exe_path, f"{prefix}/GroundEar.exe")
        for item in WINDOWS_FILES:
            path = ROOT / item
            if path.is_dir():
                add_tree(archive, path, f"{prefix}/{item}")
            elif path.is_file():
                archive.write(path, f"{prefix}/{item}")

    zip_filename = f"GroundEar-v{APP_VERSION}-Windows.zip"
    archive_path = build_archive(
        zip_filename,
        populate,
        {f"{prefix}/GroundEar.exe", f"{prefix}/src/main.py", f"{prefix}/config.yaml", f"{prefix}/requirements.txt"},
    )

    releases_dir = ROOT / "releases"
    releases_dir.mkdir(parents=True, exist_ok=True)
    release_target = releases_dir / zip_filename
    import shutil
    shutil.copy2(archive_path, release_target)
    print(f"Releases klasörüne kopyalandı: {release_target}")
    return archive_path


def package_linux() -> Path:
    prefix = f"GroundEar-v{APP_VERSION}-Linux"
    def populate(archive: zipfile.ZipFile) -> None:
        for item in LINUX_FILES:
            path = ROOT / item
            if path.is_dir():
                add_tree(archive, path, f"{prefix}/{item}")
            elif path.is_file():
                write_file(archive, path, f"{prefix}/{item}")

    zip_filename = f"GroundEar-v{APP_VERSION}-Linux.zip"
    archive_path = build_archive(
        zip_filename,
        populate,
        {f"{prefix}/src/main.py", f"{prefix}/config.yaml", f"{prefix}/GroundEar.sh"},
    )
    releases_dir = ROOT / "releases"
    releases_dir.mkdir(parents=True, exist_ok=True)
    release_target = releases_dir / zip_filename
    import shutil
    shutil.copy2(archive_path, release_target)
    print(f"Releases klasörüne kopyalandı: {release_target}")
    return archive_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=("windows", "linux", "all"), default="all")
    selected = parser.parse_args().platform
    if selected in {"windows", "all"}:
        package_windows()
    if selected in {"linux", "all"}:
        package_linux()


if __name__ == "__main__":
    main()
