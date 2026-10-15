"""
Qwen2.5 CTranslate2 INT8 GPU Çeviri Motoru (100% Çevrimdışı & Yerel).
NVIDIA RTX 3050 Ti GPU üzerinde ~1.5GB VRAM ile doğrudan Çince -> Türkçe çıkarım yapar.
Ollama veya C++ derleyiciye ihtiyaç duymadan saf CTranslate2.Generator üzerinde çalışır.
"""
import os
import sys
import glob
import time
import threading
from typing import Dict, Any, Optional
from groundear.drivers.mt.base_mt import BaseTranslator
from groundear.plugins.cleaner import clean_llm_translation

try:
    from groundear.utils.cuda_setup import setup_cuda_dlls
    setup_cuda_dlls()
except Exception as e:
    print(f"[Qwen2.5-CT2] CUDA setup uyarısı: {e}")

try:
    import ctranslate2
    HAS_CT2 = True
except ImportError:
    HAS_CT2 = False

try:
    import transformers
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False


class Qwen25CT2Translator(BaseTranslator):
    """
    Qwen2.5-1.5B / 0.5B CTranslate2 INT8 Doğrudan Çeviri Motoru.
    Gecikme: ~150-250ms (GPU INT8).
    VRAM: ~1.4GB (1.5B) veya ~500MB (0.5B).
    """

    def __init__(
        self,
        source_lang: str = "zh",
        target_lang: str = "tr",
        model_size: str = "1.5b",
        device: str = "cuda",
        config: Dict[str, Any] = None
    ):
        super().__init__(source_lang, target_lang, config)
        self.model_size = model_size.lower()
        self.device = device
        self.generator = None
        self.tokenizer = None
        self.lock = threading.Lock()
        
        self._load_model()

    def _load_model(self):
        """Model ve tokenizer'ı VRAM'e yükler."""
        if not HAS_CT2 or not HAS_TRANSFORMERS:
            raise RuntimeError("ctranslate2 ve transformers kütüphaneleri kurulu olmalıdır.")

        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
        
        # Tercih edilen ve alternatif model yolları (models/mt/ ve models/ altı)
        candidates = []
        if "0.5b" in self.model_size:
            candidates.extend([
                os.path.join(repo_root, "models", "mt", "qwen25_ct2_0.5b"),
                os.path.join(repo_root, "models", "qwen25_ct2_0.5b"),
                os.path.join(repo_root, "models", "mt", "qwen25_ct2_1.5b"),
                os.path.join(repo_root, "models", "qwen25_ct2_1.5b"),
            ])
        else:
            candidates.extend([
                os.path.join(repo_root, "models", "mt", "qwen25_ct2_1.5b"),
                os.path.join(repo_root, "models", "qwen25_ct2_1.5b"),
                os.path.join(repo_root, "models", "mt", "qwen25_ct2_0.5b"),
                os.path.join(repo_root, "models", "qwen25_ct2_0.5b"),
            ])

        model_path = next((p for p in candidates if os.path.exists(p) and os.path.exists(os.path.join(p, "model.bin"))), None)

        if not model_path:
            raise FileNotFoundError(f"Qwen2.5 CT2 modeli bulunamadı. Aranan konumlar: {candidates}")

        # CUDA uygunluğunu doğrula
        dev = self.device
        if dev == "cuda":
            try:
                if ctranslate2.get_cuda_device_count() == 0:
                    dev = "cpu"
                    print("[Qwen2.5-CT2] CUDA aygıtı bulunamadı, CPU moduna geçiliyor.")
            except Exception:
                dev = "cpu"

        compute_type = "int8"
        print(f"[Qwen2.5-CT2] Model yükleniyor: {os.path.basename(model_path)} (Aygıt: {dev}, Tip: {compute_type})...")
        t0 = time.time()

        self.generator = ctranslate2.Generator(
            model_path,
            device=dev,
            compute_type=compute_type,
            intra_threads=4 if dev == "cpu" else 1
        )
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(
            model_path,
            fix_mistral_regex=True
        )
        self.end_tokens = ["<|im_end|>", "<|endoftext|>"]

        # VRAM ve motoru ısıt (Warm-up) — CUDA DLL hatası varsa otomatik CPU'ya geç
        warmup_prompt = "<|im_start|>user\nMerhaba<|im_end|>\n<|im_start|>assistant\n"
        warmup_tokens = self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(warmup_prompt))
        try:
            self.generator.generate_batch([warmup_tokens], max_length=4, include_prompt_in_result=False)
        except Exception as warmup_err:
            if dev == "cuda":
                print(f"[Qwen2.5-CT2] CUDA çıkarımı başarısız ({warmup_err}), otomatik CPU moduna geçiliyor...")
                self.device = "cpu"
                self.generator = ctranslate2.Generator(
                    model_path,
                    device="cpu",
                    compute_type="int8",
                    intra_threads=4
                )

        dur = time.time() - t0
        print(f"[Qwen2.5-CT2] Model başarıyla yüklendi ve hazırlandı ({dur:.2f}s).")

    def set_languages(self, source_lang: str, target_lang: str):
        """Çeviri dillerini dinamik günceller."""
        with self.lock:
            self.source_lang = source_lang
            self.target_lang = target_lang
            print(f"[Qwen2.5-CT2] Çeviri dilleri güncellendi: {source_lang} ➔ {target_lang}")

    def translate(self, text: str) -> str:
        """Konuşmayı doğrudan akıcı ve doğal hedef dile çevirir."""
        if not text or not text.strip() or self.generator is None or self.tokenizer is None:
            return ""

        speech_text = text.strip()

        from groundear.core.languages import get_language_name
        src_name = get_language_name(self.source_lang)
        tgt_name = get_language_name(self.target_lang)

        # Sistem istemi (Dinamik dilli dizi ve altyazı odaklı)
        system_instruction = (
            f"Sen profesyonel bir dizi ve film altyazı çevirmenisin. "
            f"Verilen {src_name} konuşmayı doğrudan, doğal, edebi ve akıcı bir {tgt_name} diline çevir. "
            f"Asla açıklama yapma, sadece {tgt_name} çeviriyi yaz."
        )

        messages = [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": speech_text}
        ]

        with self.lock:
            try:
                prompt_text = self.tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True
                )
                tokens = self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(prompt_text))
                
                results = self.generator.generate_batch(
                    [tokens],
                    include_prompt_in_result=False,
                    end_token=self.end_tokens,
                    max_length=48,
                    sampling_temperature=0.1,
                    beam_size=1
                )
                
                if not results or not results[0].sequences:
                    return ""

                gen_tokens = results[0].sequences[0]
                gen_ids = self.tokenizer.convert_tokens_to_ids(gen_tokens)
                raw_translation = self.tokenizer.decode(gen_ids, skip_special_tokens=True).strip()

                # Temizle ve Sözlük Uygula
                from groundear.plugins.cleaner import apply_anime_glossary
                cleaned = clean_llm_translation(raw_translation, source_text=speech_text)
                return apply_anime_glossary(cleaned)

            except Exception as e:
                print(f"[Qwen2.5-CT2 Hata] Çeviri sırasında hata: {e}")
                return ""

    def unload(self):
        """VRAM ve modeli serbest bırakır."""
        with self.lock:
            if hasattr(self, "generator") and self.generator is not None:
                del self.generator
                self.generator = None
            if hasattr(self, "tokenizer") and self.tokenizer is not None:
                del self.tokenizer
                self.tokenizer = None
            import gc
            gc.collect()
