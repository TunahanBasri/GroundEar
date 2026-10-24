"""
Sinematik ve Edebi Kalite Odaklı Qwen2.5 Doğrudan Çeviri Motoru (100% Çevrimdışı).
Alibaba Qwen2.5 modeli ile tek adımda (Sıfır Pivot) Çince -> Türkçe dizi/film altyazısı üretir.
teknikanaliz.md Kural 1, 2 & 3: Tek Adımda Çıkarım, Hata Yayılımını Yok Etme ve VRAM Tasarrufu.
"""
import os
import time
import subprocess
import requests
from collections import deque
from typing import Dict, Any, Optional
from groundear.drivers.mt.base_mt import BaseTranslator
from groundear.plugins.cleaner import clean_llm_translation

# Ollama servisini yalnızca yerel makineye (127.0.0.1) bağla (Güvenlik Protokolü)
os.environ.setdefault("OLLAMA_HOST", "127.0.0.1:11434")

try:
    import ollama
    HAS_OLLAMA_PY = True
except ImportError:
    HAS_OLLAMA_PY = False

try:
    from llama_cpp import Llama
    HAS_LLAMA_CPP = True
except ImportError:
    HAS_LLAMA_CPP = False

class QwenTranslator(BaseTranslator):
    """
    Qwen2.5-3B / 1.5B GPU hızlandırmalı doğrudan çeviri motoru.
    Gereksiz İngilizce pivot basamağını ortadan kaldırır; tek adımda doğal ve edebi Türkçe üretir.
    Diyalog bütünlüğü ve zamir çözünürlüğü için kayar bağlam penceresi (sliding context window) içerir.
    """

    def __init__(self, source_lang: str = "zh", target_lang: str = "tr", model_name: Optional[str] = None, config: Dict[str, Any] = None):
        super().__init__(source_lang, target_lang, config)
        
        self.model_name = model_name or self.config.get("translation", {}).get("model_name", "qwen2.5:3b")
        self.llm_engine = None

        # Kayar bağlam penceresi (Sliding Context Window): Son 2-3 cümleyi akış ve zamir için tutar
        ctx_size = self.config.get("custom_llm", {}).get("context_window_size", 3) if self.config else 3
        self._context_history = deque(maxlen=max(1, int(ctx_size)))

        print(f"[MT-Ollama] Yerel Dil Modeli Başlatılıyor (Model: {self.model_name}, Bağlam Penceresi: {self._context_history.maxlen})...")
        self._ensure_backend()

    def _ensure_backend(self) -> None:
        """Ollama arka plan servisini doğrular veya başlatır."""
        url = "http://localhost:11434/api/tags"
        try:
            res = requests.get(url, timeout=0.8)
            if res.status_code == 200:
                return
        except Exception:
            pass

        print("[Ollama Auto-Start] Yerel Ollama servisi başlatılıyor...")
        # Windows AppData altındaki doğrudan konumu kontrol et
        ollama_bin = "ollama"
        local_appdata = os.environ.get("LOCALAPPDATA", "")
        candidate = os.path.join(local_appdata, "Programs", "Ollama", "ollama.exe")
        if os.path.exists(candidate):
            ollama_bin = candidate

        try:
            subprocess.Popen(
                [ollama_bin, "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            for _ in range(8):
                time.sleep(0.3)
                try:
                    if requests.get(url, timeout=0.3).status_code == 200:
                        print("[Ollama Auto-Start] Ollama GPU servisi aktif!")
                        return
                except Exception:
                    pass
        except Exception as e:
            print(f"[Ollama Warning] Ollama otomatik başlatılamadı: {e}")

    def _call_inference(self, prompt: str) -> str:
        """Düşük gecikmeli çıkarım (Yerel Ollama, LM Studio veya Harici API)."""
        options = {
            "temperature": 0.15,
            "num_predict": 40,
            "top_k": 20,
            "top_p": 0.8
        }

        custom_cfg = self.config.get("custom_llm", {}) if self.config else {}
        base_url = custom_cfg.get("base_url", "http://127.0.0.1:11434").rstrip("/")
        api_key = custom_cfg.get("api_key", "").strip()
        provider = custom_cfg.get("provider", "ollama").lower()

        # 1. Durum: Harici API / OpenAI Uyumlu Uç Nokta (DeepSeek, LM Studio, vLLM, OpenAI vb.)
        if api_key or provider in ("openai_compatible", "lmstudio") or "/v1" in base_url:
            endpoint = f"{base_url}/chat/completions" if not base_url.endswith("/chat/completions") else base_url
            if not endpoint.startswith("http"):
                endpoint = f"http://{endpoint}"
            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            payload = {
                "model": self.model_name,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a professional Chinese to Turkish subtitle translator. Translate into natural, idiomatic Turkish. Output ONLY the Turkish translation."
                    },
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.15,
                "max_tokens": 50
            }
            try:
                res = requests.post(endpoint, json=payload, headers=headers, timeout=2.5)
                if res.status_code == 200:
                    data = res.json()
                    choices = data.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "").strip()
            except Exception:
                pass

        # 2. Durum: Yerel Ollama Python İstemcisi
        if HAS_OLLAMA_PY and ("127.0.0.1" in base_url or "localhost" in base_url):
            try:
                from groundear.core.languages import get_language_name
                src_name = get_language_name(self.source_lang)
                tgt_name = get_language_name(self.target_lang)
                res = ollama.chat(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                f"You are a professional subtitle translator. "
                                f"Translate the given speech into natural, fluent and idiomatic {tgt_name}. "
                                f"Output ONLY the {tgt_name} translation line. "
                                f"Do NOT add character names, role labels, notes, explanations, or quotes."
                            )
                        },
                        {"role": "user", "content": prompt}
                    ],
                    options=options
                )
                msg = res.get("message", {}).get("content", "").strip()
                if msg:
                    return msg
            except Exception:
                pass

        # 3. Durum: Yerel / Uzak Ollama HTTP API (Fallback)
        from groundear.core.languages import get_language_name
        tgt_name = get_language_name(self.target_lang)
        payload = {
            "model": self.model_name,
            "prompt": f"Translate the following speech directly to natural {tgt_name} without prefixes or speaker names:\n{prompt}\nTranslation:",
            "stream": False,
            "options": options
        }
        try:
            res = requests.post(f"{base_url}/api/generate", json=payload, timeout=2.8)
            if res.status_code == 200:
                return res.json().get("response", "").strip()
        except Exception:
            pass
        return ""

    def set_languages(self, source_lang: str, target_lang: str):
        """Çeviri kaynak ve hedef dillerini dinamik günceller ve bağlamı sıfırlar."""
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.reset_context()
        print(f"[Qwen/Ollama] Çeviri dilleri güncellendi: {source_lang} ➔ {target_lang}")

    def reset_context(self):
        """Bağlam geçmişini sıfırlar (sahne değişimi veya uzun sessizlik sonrası)."""
        if hasattr(self, "_context_history"):
            self._context_history.clear()

    def translate(self, text: str) -> str:
        """
        Gelen konuşmayı tek adımda (Doğrudan) edebi ve akıcı hedef dile çevirir.
        Gereksiz İngilizce pivot yapılmaz; gecikme düşer, anlam kayıpları sıfırlanır.
        Kayar bağlam penceresi (sliding context) sayesinde önceki repliklerle zamir ve akış uyumu sağlar.
        """
        if not text or not text.strip():
            return ""

        clean_text = text.strip()

        from groundear.core.languages import get_language_name
        src_name = get_language_name(self.source_lang)
        tgt_name = get_language_name(self.target_lang)

        # Kayar bağlam penceresi blok hazırlığı
        context_block = ""
        if hasattr(self, "_context_history") and len(self._context_history) > 0:
            lines = [f"- {src} ➔ {tgt}" for src, tgt in self._context_history]
            context_block = (
                f"Önceki diyalog bağlamı (zamir ve akış referansı içindir, bunu tekrar çevirme):\n"
                + "\n".join(lines)
                + "\n\n"
            )

        prompt = (
            f"Sen profesyonel bir dizi, film ve oyun altyazı çevirmenisin. "
            f"Verilen {src_name} konuşmayı doğrudan, doğal, edebi ve akıcı bir {tgt_name} diline çevir. "
            f"Asla konuşmacı adı, diyalog etiketi veya açıklama ekleme. Sadece çeviriyi yaz:\n"
            f"{context_block}"
            f"Şimdi çevrilecek cümle:\n"
            f"{clean_text}"
        )

        raw_output = self._call_inference(prompt)
        from groundear.plugins.cleaner import apply_anime_glossary
        cleaned_tr = apply_anime_glossary(clean_llm_translation(raw_output, source_text=clean_text))

        # Eğer model çevirmek yerine girdiyi aynen geri döndürdüyse (echo)
        if cleaned_tr.strip().lower() == clean_text.lower() and self.source_lang != self.target_lang:
            return ""

        # Başarılı çeviriyi bağlam hafızasına kaydet
        if cleaned_tr and hasattr(self, "_context_history"):
            self._context_history.append((clean_text, cleaned_tr))

        return cleaned_tr

    def unload(self):
        """Qwen model referansını serbest bırakır."""
        try:
            if hasattr(self, "llm_engine") and self.llm_engine is not None:
                del self.llm_engine
                self.llm_engine = None
            import gc
            gc.collect()
        except Exception as e:
            print(f"[Qwen Warning] unload sırasında hata: {e}")

