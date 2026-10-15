"""
GroundEar :: Otomatik Sürüm Denetleyici & Hafif Güncelleme Motoru (Updater)
=============================================================================
GitHub Releases API üzerinden yeni sürümleri denetler, sürüm notlarını getirir
ve isteğe bağlı olarak sadece kaynak kodlarını güncelleyerek kullanıcının devasa
model veya çalışma ortamı paketlerini yeniden indirmesini önler.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import urllib.error
import zipfile
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, Callable

import groundear

from groundear.utils.logger import get_logger
logger = get_logger()

GITHUB_REPO = "TunahanBasri/GroundEar"
API_LATEST_RELEASE_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
API_RELEASES_LIST_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases"


def parse_semver(version_str: str) -> Tuple[int, int, int]:
    """'v2.0.2', '2.0.2-beta' veya '2.0' gibi sürümleri (major, minor, patch) tamsayı demetine çevirir."""
    clean = re.sub(r"^[^\d]*", "", str(version_str).strip())
    match = re.match(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?", clean)
    if not match:
        return (0, 0, 0)
    major = int(match.group(1) or 0)
    minor = int(match.group(2) or 0)
    patch = int(match.group(3) or 0)
    return (major, minor, patch)


def is_version_newer(latest_version: str, current_version: str) -> bool:
    """latest_version, current_version'dan daha güncel mi?"""
    return parse_semver(latest_version) > parse_semver(current_version)


def check_for_updates(timeout_sec: float = 4.0) -> Optional[Dict[str, Any]]:
    """
    GitHub üzerinden en son yayınlanan sürümü denetler.
    Tüm adımları loglar. Ağ hatası durumunda None döner.
    """
    current_ver = getattr(groundear, "__version__", "0.0.0")
    logger.info("[Updater] Güncelleme denetimi başlatıldı. Mevcut sürüm: v%s", current_ver)

    headers = {
        "User-Agent": f"GroundEar-Updater/{current_ver}",
        "Accept": "application/vnd.github.v3+json",
    }

    # GroundEar Releases listesi dene
    urls_to_try = [API_LATEST_RELEASE_URL, API_RELEASES_LIST_URL]
    data = None

    for target_url in urls_to_try:
        try:
            logger.debug("[Updater] GitHub API sorgulanıyor: %s", target_url)
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout_sec) as response:
                if response.status == 200:
                    raw_json = response.read().decode("utf-8")
                    parsed = json.loads(raw_json)
                    if isinstance(parsed, list):
                        if parsed:
                            data = parsed[0]
                            break
                    elif isinstance(parsed, dict):
                        data = parsed
                        break
        except urllib.error.HTTPError as http_err:
            logger.warning("[Updater] GitHub API HTTP hatası (%s): %s", target_url, http_err)
        except Exception as err:
            logger.warning("[Updater] GitHub bağlantı hatası (%s): %s", target_url, err)

    if not data or not isinstance(data, dict):
        logger.info("[Updater] GitHub üzerinde yeni sürüm kaydı bulunamadı veya ağ kapalı.")
        return None

    tag_name = data.get("tag_name", "").strip()
    latest_ver_clean = tag_name.lstrip("v")
    has_update = is_version_newer(latest_ver_clean, current_ver)

    logger.info(
        "[Updater] Denetim tamamlandı. En son sürüm: %s (Etiket: %s), Güncelleme mevcut mu: %s",
        latest_ver_clean, tag_name, has_update
    )

    assets = []
    for asset in data.get("assets", []):
        assets.append({
            "name": asset.get("name"),
            "size": asset.get("size"),
            "download_url": asset.get("browser_download_url"),
        })

    return {
        "has_update": has_update,
        "current_version": current_ver,
        "latest_version": latest_ver_clean,
        "tag_name": tag_name,
        "title": data.get("name", tag_name),
        "release_notes": data.get("body", ""),
        "html_url": data.get("html_url", f"https://github.com/{GITHUB_REPO}/releases"),
        "zipball_url": data.get("zipball_url", ""),
        "assets": assets,
    }


def apply_source_patch(
    zipball_url: str,
    project_root: Optional[Path] = None,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> bool:
    """
    GitHub zipball arşivinden yalnızca src/ ve config/ dosyalarını çekerek
    hafif güncelleme (patch) uygular. Modelleri ve Python runtime'ını ellemez.
    """
    if project_root is None:
        project_root = Path(__file__).resolve().parents[3]

    if progress_callback:
        progress_callback("Güncelleme paketi indiriliyor...")

    temp_dir = Path(tempfile.mkdtemp(prefix="groundear_update_"))
    archive_path = temp_dir / "update.zip"

    try:
        req = urllib.request.Request(
            zipball_url,
            headers={"User-Agent": "GroundEar-Updater"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp, open(archive_path, "wb") as out_f:
            shutil.copyfileobj(resp, out_f)

        if progress_callback:
            progress_callback("Arşiv ayıklanıyor...")

        extract_dir = temp_dir / "extracted"
        with zipfile.ZipFile(archive_path, "r") as zf:
            zf.extractall(extract_dir)

        # GitHub zipball içinde tek bir kök klasör olur (örn. TunahanBasri-GroundEar-abc123)
        roots = [p for p in extract_dir.iterdir() if p.is_dir()]
        if not roots:
            return False
        incoming_root = roots[0]

        incoming_src = incoming_root / "src"
        target_src = project_root / "src"

        if not incoming_src.exists():
            return False

        if progress_callback:
            progress_callback("Kaynak kodlar güncelleniyor...")

        # Mevcut src'nin yedeğini al
        backup_src = project_root / "src_backup_pre_update"
        if backup_src.exists():
            shutil.rmtree(backup_src, ignore_errors=True)
        shutil.copytree(target_src, backup_src)

        try:
            # src içeriğini güncelle
            for item in incoming_src.iterdir():
                dest = target_src / item.name
                if item.is_dir():
                    shutil.copytree(item, dest, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, dest)

            # Başarılı olursa yedeği sil
            shutil.rmtree(backup_src, ignore_errors=True)
            if progress_callback:
                progress_callback("Güncelleme başarıyla tamamlandı!")
            return True
        except Exception as e:
            # Hata durumunda yedeği geri yükle
            if backup_src.exists():
                shutil.rmtree(target_src, ignore_errors=True)
                shutil.move(str(backup_src), str(target_src))
            raise e

    except Exception as e:
        if progress_callback:
            progress_callback(f"Güncelleme başarısız: {e}")
        return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
