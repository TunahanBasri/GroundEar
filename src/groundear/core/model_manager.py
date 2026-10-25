"""
GroundEar :: Model Yöneticisi & Dinamik Model Keşif Motoru (ModelManager)
=============================================================================
1. İki Klasörlü Dinamik Sistem:
   - models/stt/  -> Sesi Yazıya Döken Modeller (Speech-to-Text)
   - models/mt/   -> Nöral Çeviri Modelleri (Machine Translation)
   - models/vad/  -> Ses Aktivite Filtresi (Silero VAD)

2. Dinamik Keşif & Model İndirici:
   - Sabit isimler YOKTUR. Klasör isimleri dinamik değişken olarak okunur.
   - Kullanıcı 'cevirenmodel2.7b' koysa bile arayüzde doğrudan listelenir.
   - Hugging Face ve Ollama üzerinden tek tıkla arayüzden model indirme desteği sunar.
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

def get_shared_models_dir() -> Path:
    """İşletim sistemi seviyesinde tüm GroundEar sürümleri için paylaşılan ortak model havuzu."""
    if sys.platform == "win32":
        local_app_data = os.environ.get("LOCALAPPDATA")
        base = Path(local_app_data) if local_app_data else Path.home() / "AppData" / "Local"
        return base / "GroundEar" / "models"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "GroundEar" / "models"
    else:
        xdg_cache = os.environ.get("XDG_CACHE_HOME")
        base = Path(xdg_cache) if xdg_cache else Path.home() / ".cache"
        return base / "groundear" / "models"


# Proje kök dizini tespiti (Taşınabilir / Yerel Mod)
def get_models_dir() -> Path:
    candidates = []
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).parent
        candidates.extend([
            exe_dir / "models",
            exe_dir.parent / "models",
            exe_dir.parent.parent / "models",
        ])
    else:
        candidates.append(Path(__file__).resolve().parents[3] / "models")
    candidates.extend([
        Path.cwd() / "models",
        Path.cwd().parent / "models",
    ])
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]


MODELS_DIR = get_models_dir()
SHARED_MODELS_DIR = get_shared_models_dir()


# ── Popüler ve Önerilen İndirilebilir Modeller Kataloğu ───────────────────────
AVAILABLE_PRESET_MODELS = [
    # 🎙️ SES TANIMA (STT) MODELLERİ
    {
        "id": "sensevoice",
        "name": "Alibaba SenseVoice-Small (INT8 ONNX)",
        "category": "stt",
        "size_str": "~110 MB",
        "description": "Ultra hızlı (~35ms), CPU'da 0 MB VRAM ile ses tanıma [Önerilen / Başlangıç]",
        "repo_id": "nocmt/SenseVoiceSmall-INT8-ONNX",
    },
    {
        "id": "paraformer",
        "name": "Alibaba Paraformer-Large (INT8 ONNX)",
        "category": "stt",
        "size_str": "~450 MB",
        "description": "Deyimler, anime ve karmaşık telaffuzlar için yüksek doğruluk [Önerilen]",
        "repo_id": "csukuangfj/sherpa-onnx-paraformer-zh-2023-03-28",
    },
    {
        "id": "whisper-large-v3-turbo",
        "name": "OpenAI Whisper Large-v3-Turbo (CT2)",
        "category": "stt",
        "size_str": "~1.6 GB",
        "description": "Çok dilli, yüksek hassasiyetli küresel konuşma tanıma",
        "repo_id": "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
    },
    {
        "id": "firered_asr_large",
        "name": "Xiaohongshu FireRedASR-AED (INT8 ONNX)",
        "category": "stt",
        "size_str": "~1.65 GB",
        "description": "AISHELL-1 %0.57 CER doğruluk lideri, haber ve şarkılar için [Yeni]",
        "repo_id": "csukuangfj/sherpa-onnx-fire-red-asr-large-zh_en-2025-02-16",
    },
    {
        "id": "parakeet-tdt-0.6b-v2",
        "name": "NVIDIA Parakeet-TDT 0.6B v2 (INT8 ONNX)",
        "category": "stt",
        "size_str": "~630 MB",
        "description": "İngilizce oyun ve hikaye diyalogları için lider (%5.5 WER, 0 MB VRAM, CPU) [Yeni]",
        "repo_id": "csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8",
    },
    # 🧠 NÖRAL ÇEVİRİ (MT) MODELLERİ
    {
        "id": "hy_mt2_1.8b",
        "name": "Tencent Hy-MT2 1.8B (GGUF Q4_K_M)",
        "category": "mt",
        "size_str": "~1.08 GB",
        "description": "33 dilde native çeviri, haber jargonu ve kayar bağlam uyumlu [Yeni]",
        "repo_id": "tencent/Hy-MT2-1.8B-GGUF",
    },
    {
        "id": "nllb_ct2_1.3b",
        "name": "Meta NLLB-200 1.3B (CT2 INT8)",
        "category": "mt",
        "size_str": "~1.3 GB",
        "description": "Ultra hızlı (~60ms) doğrudan Türkçe çeviri (3D Oyunlar için ideal) [Önerilen]",
        "repo_id": "OpenNMT/nllb-200-distilled-1.3B-ct2-int8",
    },
    {
        "id": "madlad400_3b_ct2",
        "name": "Google MADLAD-400 3B (CT2 INT8)",
        "category": "mt",
        "size_str": "~3.1 GB",
        "description": "Dizi, film ve görsel romanlar için akıcı SOV Türkçe edebi çeviri [Önerilen]",
        "repo_id": "SoybeanMilk/madlad400-3b-mt-ct2-int8_float16",
    },
    {
        "id": "nllb_ct2_600m",
        "name": "Meta NLLB-200 600M (CT2 INT8)",
        "category": "mt",
        "size_str": "~600 MB",
        "description": "Düşük kaynaklı CPU ve eski dizüstü bilgisayarlar için hafif model",
        "repo_id": "JustFrederik/nllb-200-distilled-600M-ct2-int8",
    },
    {
        "id": "nllb_ct2_3.3b",
        "name": "Meta NLLB-200 3.3B (CT2 INT8)",
        "category": "mt",
        "size_str": "~3.2 GB",
        "description": "Geniş sözlük ve yüksek doğruluklu nöral çeviri (~3.1 GB VRAM)",
        "repo_id": "OpenNMT/nllb-200-3.3B-ct2-int8",
    },
]


def get_hf_cache_dir() -> Optional[Path]:
    """Sistemdeki Hugging Face hub cache dizinini evrensel olarak tespit eder."""
    hf_home = os.environ.get("HF_HOME")
    if hf_home:
        p = Path(hf_home) / "hub"
        if p.exists():
            return p
    default_p = Path.home() / ".cache" / "huggingface" / "hub"
    if default_p.exists():
        return default_p
    return None


def get_model_path(category: str, model_name: str) -> Path:
    """
    Model yolunu models/stt, models/mt, proje kökü ve
    sistemdeki HuggingFace Cache (~/.cache/huggingface/hub) içinde arar.
    Yaygın isim varyasyonlarını (alias) doğru CT2 klasörüne yönlendirir.
    """
    name_clean = model_name.strip()
    name_lower = name_clean.lower()

    ALIAS_MAP = {
        "nllb_1.3b": "nllb_ct2_1.3b",
        "nllb-1.3b": "nllb_ct2_1.3b",
        "nllb_1_3b": "nllb_ct2_1.3b",
        "nllb_3.3b": "nllb_ct2_3.3b",
        "nllb-3.3b": "nllb_ct2_3.3b",
        "nllb_3_3b": "nllb_ct2_3.3b",
        "nllb_600m": "nllb_ct2_600m",
        "madlad": "madlad400_3b_ct2",
        "madlad400": "madlad400_3b_ct2",
        "madlad400_3b": "madlad400_3b_ct2",
        "qwen25_1.5b": "qwen25_ct2_1.5b",
        "qwen25_0.5b": "qwen25_ct2_0.5b",
        "whisper_small": "whisper",
        "whisper_turbo": "whisper-large-v3-turbo",
        "firered": "firered_asr_large",
        "fireredasr": "firered_asr_large",
        "hy-mt2": "hy_mt2_1.8b",
        "hymt2": "hy_mt2_1.8b",
        "parakeet": "parakeet-tdt-0.6b-v2",
        "parakeet-tdt": "parakeet-tdt-0.6b-v2",
        "parakeet_tdt": "parakeet-tdt-0.6b-v2",
        "parakeet-tdt-0.6b": "parakeet-tdt-0.6b-v2",
        "parakeet_tdt_0.6b": "parakeet-tdt-0.6b-v2",
        "parakeet-tdt-0.6b-v2-gpu": "parakeet-tdt-0.6b-v2",
        "parakeet_gpu": "parakeet-tdt-0.6b-v2",
        "parakeet-gpu": "parakeet-tdt-0.6b-v2",
    }
    resolved_name = ALIAS_MAP.get(name_lower, name_clean)

    candidates = [
        MODELS_DIR / category / resolved_name,
        SHARED_MODELS_DIR / category / resolved_name,
        MODELS_DIR / resolved_name,
        SHARED_MODELS_DIR / resolved_name,
        Path.cwd() / "models" / category / resolved_name,
        Path.cwd() / "models" / resolved_name,
        MODELS_DIR / category / name_clean,
        SHARED_MODELS_DIR / category / name_clean,
        MODELS_DIR / name_clean,
        SHARED_MODELS_DIR / name_clean,
    ]
    for c in candidates:
        if c.exists():
            return c

    # Hugging Face Cache İçinde Ara (Sadece CTranslate2 model.bin / ONNX içerenleri kabul et)
    hf_cache = get_hf_cache_dir()
    if hf_cache:
        for hub_dir in hf_cache.glob(f"models--*{name_clean}*"):
            if hub_dir.is_dir():
                snapshots = hub_dir / "snapshots"
                if snapshots.exists():
                    sub_dirs = [s for s in snapshots.iterdir() if s.is_dir() and ((s / "model.bin").exists() or (s / "model.int8.onnx").exists())]
                    if sub_dirs:
                        return sub_dirs[0]

    return candidates[0]


def get_installed_local_models() -> Dict[str, List[str]]:
    """
    Yerel diskteki modelleri DİNAMİK olarak tespit eder.
    Hem models/ klasörünü hem de kullanıcının Hugging Face cache'ini tarar.
    Tekrarlı indirme yapmaz, disk tasarrufu sağlar.
    """
    result: Dict[str, List[str]] = {
        "stt": [],
        "mt": [],
        "vad": []
    }

    # 1. models/mt/ ve models/stt/ Dinamik Taraması (Yerel ve Ortak Havuz)
    search_dirs = [MODELS_DIR]
    if SHARED_MODELS_DIR.resolve() != MODELS_DIR.resolve():
        search_dirs.append(SHARED_MODELS_DIR)

    for base_dir in search_dirs:
        if not base_dir.exists():
            continue

        mt_dir = base_dir / "mt"
        if mt_dir.exists():
            for d in mt_dir.iterdir():
                if d.is_dir():
                    has_model = (
                        (d / "model.bin").exists() or
                        (d / "model.onnx").exists() or
                        (d / "config.json").exists() or
                        any(d.glob("*.bin")) or
                        any(d.glob("*.gguf")) or
                        any(d.glob("*.safetensors"))
                    )
                    if has_model and d.name not in result["mt"]:
                        result["mt"].append(d.name)

        stt_dir = base_dir / "stt"
        if stt_dir.exists():
            for d in stt_dir.iterdir():
                if d.is_dir():
                    has_stt = (
                        (d / "model.int8.onnx").exists() or
                        (d / "model.onnx").exists() or
                        (d / "tokens.txt").exists() or
                        "whisper" in d.name.lower() or
                        any(d.glob("*.onnx"))
                    )
                    if has_stt and d.name not in result["stt"]:
                        result["stt"].append(d.name)

        vad_dir = base_dir / "vad"
        if vad_dir.exists():
            for f in vad_dir.glob("*.onnx"):
                if f.stem not in result["vad"]:
                    result["vad"].append(f.stem)
        if (base_dir / "silero_vad.onnx").exists() and "silero_vad" not in result["vad"]:
            result["vad"].append("silero_vad")

        # Geriye dönük uyumluluk: kökteki eski modeller
        for d in base_dir.iterdir():
            if d.is_dir() and d.name not in ("stt", "mt", "vad"):
                name_l = d.name.lower()
                if any(k in name_l for k in ("nllb", "madlad", "qwen", "translate")):
                    if d.name not in result["mt"]:
                        result["mt"].append(d.name)
                elif any(k in name_l for k in ("sensevoice", "paraformer", "whisper", "asr")):
                    if d.name not in result["stt"]:
                        result["stt"].append(d.name)

    # 2. Hugging Face Cache (~/.cache/huggingface/hub) Taraması (Sıfır Ekstra Disk Alanı)
    hf_cache = get_hf_cache_dir()
    if hf_cache:
        for hub_dir in hf_cache.glob("models--*"):
            if not hub_dir.is_dir():
                continue
            name_lower = hub_dir.name.lower()
            # Snapshots klasöründe geçerli ağırlık var mı kontrol et
            snapshots = hub_dir / "snapshots"
            if not snapshots.exists():
                continue
            valid_snap = any(s.is_dir() for s in snapshots.iterdir())
            if not valid_snap:
                continue

            # CTranslate2 uyumlu mu kontrol et (model.bin var mı?)
            has_ct2_file = False
            for s in snapshots.iterdir():
                if s.is_dir() and ((s / "model.bin").exists() or (s / "model.int8.onnx").exists()):
                    has_ct2_file = True
                    break
            
            # Sadece CTranslate2 ile doğrudan GPU'ya yüklenebilir modelleri ekle
            if not has_ct2_file:
                continue

            short_id = hub_dir.name.split("--")[-1]

            if any(k in name_lower for k in ("nllb", "madlad", "opus-mt", "qwen", "translate")):
                if short_id not in result["mt"]:
                    result["mt"].append(short_id)
            elif any(k in name_lower for k in ("whisper", "sensevoice", "paraformer", "asr")):
                if short_id not in result["stt"]:
                    result["stt"].append(short_id)

    # Parakeet kuruluysa GPU CUDA varyantını da dinamik seçenek olarak listele
    if "parakeet-tdt-0.6b-v2" in result["stt"] and "parakeet-tdt-0.6b-v2-gpu" not in result["stt"]:
        result["stt"].append("parakeet-tdt-0.6b-v2-gpu")

    return result


def get_model_display_name(model_id: str) -> str:
    """Model klasör adı veya kimliğini güzel, açıklayıcı bir arayüz etiketine çevirir."""
    try:
        from groundear.ui.i18n import t
    except ImportError:
        def t(key, **kwargs): return key

    lookup_keys = {
        "madlad400_3b_ct2": "model_name_madlad",
        "nllb_ct2_1.3b": "model_name_nllb_1_3b",
        "nllb_ct2_3.3b": "model_name_nllb_3_3b",
        "nllb_ct2_600m": "model_name_nllb_600m",
        "qwen25_ct2_1.5b": "model_name_qwen_1_5b",
        "qwen25_ct2_0.5b": "model_name_qwen_0_5b",
        "paraformer": "model_name_paraformer",
        "sensevoice": "model_name_sensevoice",
        "whisper-large-v3-turbo": "model_name_whisper_turbo",
        "whisper": "model_name_whisper_small",
        "firered_asr_large": "model_name_firered",
        "parakeet": "model_name_parakeet",
        "parakeet-tdt": "model_name_parakeet",
        "parakeet-tdt-0.6b-v2": "model_name_parakeet",
        "parakeet-tdt-0.6b-v2-gpu": "model_name_parakeet_gpu",
        "parakeet_gpu": "model_name_parakeet_gpu",
        "parakeet-gpu": "model_name_parakeet_gpu",
        "hy_mt2_1.8b": "model_name_hy_mt2",
    }
    if model_id in lookup_keys:
        return t(lookup_keys[model_id])
    # Kullanıcının eklediği özel model klasör adı (örn: cevirenmodel2.7b)
    return t("local_model_prefix", id=model_id)


def get_installed_ollama_models(host: Optional[str] = None) -> List[str]:
    """
    Kullanıcının bilgisayarında veya yerel ağında çalışan Ollama servisine bağlanarak
    yüklü modelleri çeker. Host belirtilmediyse sırasıyla:
    1. OLLAMA_HOST ortam değişkenine,
    2. Varsayılan http://127.0.0.1:11434 adresine bakar.
    """
    if not host:
        host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    if not host.startswith("http://") and not host.startswith("https://"):
        host = f"http://{host}"
    try:
        import requests
        res = requests.get(f"{host.rstrip('/')}/api/tags", timeout=0.2)
        if res.status_code == 200:
            models_data = res.json().get("models", [])
            return [m.get("name") for m in models_data if m.get("name")]
    except Exception:
        pass
    return []


def download_hf_model(
    repo_id: str,
    target_folder_name: str = "",
    category: str = "mt",
    status_callback=None,
    cancel_event: Optional[Any] = None
) -> bool:
    """
    HuggingFace reposundan modeli doğrudan models/<category>/<folder_name>
    dizinine indirir. cancel_event verilirse iptal durumunu kontrol eder.
    """
    try:
        from huggingface_hub import snapshot_download
        if not target_folder_name:
            target_folder_name = repo_id.split("/")[-1]

        # Taşınabilir / yerel models/ klasörünü öncelikli oluştur ve kullan
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        target_dir = MODELS_DIR / category / target_folder_name
        target_dir.mkdir(parents=True, exist_ok=True)

        if cancel_event and getattr(cancel_event, "is_set", lambda: False)():
            if status_callback:
                status_callback("İndirme kullanıcı tarafından iptal edildi.")
            return False

        if status_callback:
            status_callback(f"İndirme başlatıldı: {repo_id} -> {category}/{target_folder_name}")

        snapshot_download(
            repo_id=repo_id,
            local_dir=str(target_dir),
            resume_download=True
        )

        if cancel_event and getattr(cancel_event, "is_set", lambda: False)():
            if status_callback:
                status_callback("İndirme iptal edildi.")
            return False

        if status_callback:
            status_callback(f"Başarıyla indirildi: {target_folder_name}")
        return True
    except Exception as e:
        if status_callback:
            status_callback(f"Hata: {e}")
        return False


def pull_ollama_model(model_name: str, host: Optional[str] = None, status_callback=None) -> bool:
    """Ollama servisi üzerinden arka planda model çeker (dinamik OLLAMA_HOST destekli)."""
    import requests
    if not host:
        host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    if not host.startswith("http://") and not host.startswith("https://"):
        host = f"http://{host}"
    try:
        if status_callback:
            status_callback(f"Ollama modeli çekiliyor: {model_name}...")
        res = requests.post(f"{host.rstrip('/')}/api/pull", json={"name": model_name, "stream": False}, timeout=600)
        if res.status_code == 200:
            if status_callback:
                status_callback(f"Ollama modeli hazır: {model_name}")
            return True
    except Exception as e:
        if status_callback:
            status_callback(f"Ollama çekme hatası: {e}")
    return False


def test_api_endpoint(base_url: str, api_key: str = "") -> bool:
    """Harici bir OpenAI / LMStudio / DeepSeek uyumlu API'yi doğrular."""
    try:
        import requests
        headers = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        res = requests.get(f"{base_url.rstrip('/')}/models", headers=headers, timeout=1.5)
        return res.status_code == 200
    except Exception:
        return False


def import_local_model_folder(source_path: Path, category: str = "stt") -> Optional[str]:
    """
    Kullanıcının bilgisayarındaki yerel model klasörünü GroundEar models/<category>/
    altına güvenle bağlar veya kopyalar.
    Başarılı olursa model klasör adını döner, hata durumunda None döner.
    """
    try:
        src = Path(source_path).resolve()
        if not src.exists() or not src.is_dir():
            return None

        # Hedef: models/<category>/<klasor_adi>
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        cat_dir = MODELS_DIR / category
        cat_dir.mkdir(parents=True, exist_ok=True)

        target_dir = cat_dir / src.name
        if target_dir.resolve() != src.resolve():
            import shutil
            if not target_dir.exists():
                try:
                    # Windows symlink dene (hızlı & sıfır disk alanı)
                    os.symlink(str(src), str(target_dir), target_is_directory=True)
                except (OSError, AttributeError):
                    # Yetki yoksa veya farklı sürücüdeyse doğrudan kopyala
                    shutil.copytree(str(src), str(target_dir))

        return src.name
    except Exception as e:
        print(f"[ModelManager] Yerel model ekleme hatası: {e}")
        return None

