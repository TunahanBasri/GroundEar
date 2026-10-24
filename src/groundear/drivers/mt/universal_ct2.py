"""
GroundEar :: Evrensel CTranslate2 Çeviri Motoru (UniversalCT2Translator)
=============================================================================
models/mt/ altındaki HERHANGİ bir CTranslate2 modelini (NLLB, MADLAD, Marian,
Qwen veya kullanıcının eklediği 'cevirenmodel2.7b' gibi özel modelleri)
otomatik olarak yükler, tokenizer'ını çözer ve çıkarım yapar.
"""

import os
import sys
import time
import threading
from pathlib import Path
from typing import Dict, Any, Optional, List

from groundear.drivers.mt.base_mt import BaseTranslator
from groundear.core.model_manager import get_model_path
from groundear.core.languages import resolve_nllb_code, resolve_madlad_prefix
from groundear.utils.cuda_setup import setup_cuda_dlls

setup_cuda_dlls()

try:
    import ctranslate2
    HAS_CT2 = True
except ImportError:
    HAS_CT2 = False

try:
    import sentencepiece as spm
    HAS_SPM = True
except ImportError:
    HAS_SPM = False

try:
    from transformers import AutoTokenizer
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False


from groundear.utils.logger import get_logger
logger = get_logger()


class UniversalCT2Translator(BaseTranslator):
    """
    Dinamik, modelden bağımsız CTranslate2 INT8/INT4/FP16 çeviri sürücüsü.
    Klasör adı ne olursa olsun tokenizer ve ağırlıkları otomatik bağlar.
    """

    def __init__(
        self,
        model_name: str = "universal",
        source_lang: str = "zh",
        target_lang: str = "tr",
        compute_type: str = "auto",
        device: str = "auto",
        config: Dict[str, Any] = None,
        model_dir: Optional[Any] = None,
        beam_size: Optional[int] = None,
        repetition_penalty: Optional[float] = None,
        model_family: Optional[str] = None
    ):
        super().__init__(source_lang, target_lang, config)
        self.model_name = model_name
        if model_dir is not None:
            self.model_dir = Path(model_dir)
        else:
            self.model_dir = get_model_path("mt", model_name)
        self.compute_type = compute_type
        # Çözümleme (decoding) ayarları: config.yaml > translation altından okunur.
        # NMT'de repetition_penalty meşru tekrar eden alt-kelimeleri (Türkçe ekler,
        # noktalama) de cezalandırır; döngü koruması için no_repeat_ngram_size kullanılır.
        tr_cfg = (config or {}).get("translation", {}) or {}
        self.beam_size = max(1, int(beam_size if beam_size is not None else tr_cfg.get("beam_size", 2)))
        self.repetition_penalty = float(repetition_penalty if repetition_penalty is not None else tr_cfg.get("repetition_penalty", 1.0))
        self.no_repeat_ngram_size = int(tr_cfg.get("no_repeat_ngram_size", 3))
        # Çıktı uzunluğu kaynakla orantılı sınırlanır: max_len = a * kaynak_token + b
        self.max_len_a = float(tr_cfg.get("max_len_a", 3.0))
        self.max_len_b = int(tr_cfg.get("max_len_b", 10))
        self.model_family = model_family or self._detect_model_family()
        self.translator = None
        self.sp = None
        self.hf_tokenizer = None
        self.lock = threading.Lock()

        # Aygıt Tespiti (CUDA öncelikli)
        if device == "auto":
            self.device = "cuda" if (HAS_CT2 and ctranslate2.get_cuda_device_count() > 0) else "cpu"
        else:
            self.device = device

        if not HAS_CT2:
            logger.error("[UniversalCT2] ctranslate2 kütüphanesi kurulu değil!")
            return

        self._load_model()

    def _detect_model_family(self) -> str:
        name_lower = (self.model_name or "").lower()
        dir_name = self.model_dir.name.lower() if hasattr(self, "model_dir") and self.model_dir else ""
        if "madlad" in name_lower or "madlad" in dir_name:
            return "madlad"
        if "nllb" in name_lower or "nllb" in dir_name:
            return "nllb"
        return "generic"

    def _load_model(self):
        """Modeli ve tokenizer'ı klasör içeriğine göre otomatik başlatır."""
        if not self.model_dir.exists():
            logger.error(f"[UniversalCT2 Hata] Model dizini bulunamadı: {self.model_dir}")
            return

        # GGUF / Ollama Modeli Kontrolü (CTranslate2 GGUF çalıştıramaz)
        gguf_files = list(self.model_dir.glob("*.gguf"))
        has_ct2_model = (self.model_dir / "model.bin").exists() or (self.model_dir / "model.safetensors").exists()
        if gguf_files and not has_ct2_model:
            logger.warning(
                f"[UniversalCT2] '{self.model_name}' dizininde GGUF formatlı model ({gguf_files[0].name}) tespit edildi. "
                f"CTranslate2 motoru GGUF formatını desteklemez; bu model Ollama/LLM sağlayıcısı ile çalıştırılmalıdır."
            )
            return

        t0 = time.time()
        logger.info(f"[UniversalCT2] Model yükleniyor: {self.model_name} (Aygıt: {self.device}, Yol: {self.model_dir})")

        # 1. Tokenizer Tespiti
        sp_candidate = self.model_dir / "sentencepiece.model"
        if not sp_candidate.exists():
            sp_candidate = self.model_dir / "spiece.model"

        if sp_candidate.exists() and HAS_SPM:
            try:
                self.sp = spm.SentencePieceProcessor()
                self.sp.load(str(sp_candidate))
                logger.info(f"[UniversalCT2] SentencePiece tokenizer yüklendi: {sp_candidate.name}")
            except Exception as e:
                logger.warning(f"[UniversalCT2 Warning] SentencePiece yükleme hatası: {e}")

        if HAS_TRANSFORMERS and (self.sp is None or (self.model_dir / "tokenizer.json").exists()):
            try:
                src_lang = "zho_Hans" if "nllb" in self.model_name.lower() else self.source_lang
                self.hf_tokenizer = AutoTokenizer.from_pretrained(
                    str(self.model_dir),
                    src_lang=src_lang,
                    local_files_only=True
                )
                logger.info(f"[UniversalCT2] HuggingFace AutoTokenizer yüklendi: {self.model_name}")
            except Exception as e:
                try:
                    self.hf_tokenizer = AutoTokenizer.from_pretrained(str(self.model_dir))
                    logger.info(f"[UniversalCT2] HuggingFace AutoTokenizer yüklendi: {self.model_name}")
                except Exception as ex:
                    logger.warning(f"[UniversalCT2 Warning] HF Tokenizer yükleme hatası: {ex}")

        # 2. CTranslate2 Translator / Generator Başlatma
        compute_mode = "int8" if self.device == "cuda" else "int8"
        if self.compute_type not in ("auto", "default"):
            compute_mode = self.compute_type

        try:
            self.translator = ctranslate2.Translator(
                str(self.model_dir),
                device=self.device,
                device_index=0 if self.device == "cuda" else 0,
                compute_type=compute_mode,
                inter_threads=1,
                intra_threads=4
            )
            logger.info(f"[UniversalCT2] Model başarıyla GPU/CPU'ya alındı ({time.time() - t0:.2f}s)!")
        except Exception as e:
            logger.warning(f"[UniversalCT2 Warning] {compute_mode} yükleme başarısız ({e}), 'auto' deneniyor...")
            try:
                self.translator = ctranslate2.Translator(
                    str(self.model_dir),
                    device=self.device,
                    compute_type="auto"
                )
                logger.info(f"[UniversalCT2] Model 'auto' modunda yüklendi ({time.time() - t0:.2f}s).")
            except Exception as ex:
                logger.warning(f"[UniversalCT2 Warning] CUDA başlatılamadı ({ex}), CPU moduna geçiliyor...")
                try:
                    self.device = "cpu"
                    self.translator = ctranslate2.Translator(
                        str(self.model_dir),
                        device="cpu",
                        compute_type="int8",
                        intra_threads=4
                    )
                    logger.info(f"[UniversalCT2] Model başarıyla CPU moduna alındı ({time.time() - t0:.2f}s).")
                except Exception as fatal_ex:
                    logger.error(f"[UniversalCT2 Critical] Model başlatılamadı: {fatal_ex}")

        # CUDA DLL Doğrulama ve Isınma (Warmup) Testi
        if self.device == "cuda" and self.translator is not None:
            try:
                self.translator.translate_batch([[" "]], target_prefix=[[" "]])
            except Exception as cuda_err:
                logger.warning(f"[UniversalCT2] CUDA inferansı başarısız ({cuda_err}). Otomatik CPU moduna geçiliyor...")
                try:
                    self.device = "cpu"
                    self.translator = ctranslate2.Translator(
                        str(self.model_dir),
                        device="cpu",
                        compute_type="int8",
                        intra_threads=4
                    )
                    logger.info(f"[UniversalCT2] Model başarıyla CPU moduna geçirildi ({time.time() - t0:.2f}s).")
                except Exception as cpu_fallback_err:
                    logger.error(f"[UniversalCT2 Critical] CPU fallback de başarısız: {cpu_fallback_err}")

    def set_languages(self, source_lang: str, target_lang: str):
        with self.lock:
            self.source_lang = source_lang
            self.target_lang = target_lang
            if self.hf_tokenizer is not None and "nllb" in self.model_name.lower():
                try:
                    self.hf_tokenizer.src_lang = resolve_nllb_code(source_lang, "zho_Hans")
                except Exception:
                    pass
            print(f"[UniversalCT2] Çeviri dilleri güncellendi: {source_lang} ➔ {target_lang}")

    def _postprocess(self, text: str, source_text: str = "") -> str:
        """Çıktıyı LLM meta-chatter filtrelerinden, tekrar temizleyiciden ve modüler anime sözlüğünden geçirir."""
        if not text:
            return ""
        try:
            from groundear.plugins.cleaner import clean_llm_translation, deduplicate_repetitions, apply_anime_glossary
            cleaned = clean_llm_translation(text, source_text=source_text)
            deduped = deduplicate_repetitions(cleaned)
            return apply_anime_glossary(deduped)
        except Exception:
            return text.strip()

    def _decode_kwargs(self, n_src_tokens: int) -> Dict[str, Any]:
        """Tüm model aileleri için ortak CTranslate2 çözümleme parametreleri."""
        max_len = int(self.max_len_a * max(1, n_src_tokens) + self.max_len_b)
        return {
            "beam_size": self.beam_size,
            "repetition_penalty": self.repetition_penalty,
            "no_repeat_ngram_size": self.no_repeat_ngram_size,
            "max_decoding_length": max(8, min(128, max_len)),
        }

    def translate_batch(self, texts: List[str]) -> List[str]:
        """Birden fazla metni toplu olarak çevirir."""
        if not texts:
            return []
        return [self.translate(t) for t in texts]

    def translate(self, text: str) -> str:
        """Gelen metni kaynak dilden hedef dile çevirir."""
        if not text or not text.strip() or self.translator is None:
            return ""

        clean_text = text.strip()

        with self.lock:
            # Model türüne göre önek (prefix) optimizasyonu
            name_lower = self.model_name.lower()

            # 1. MADLAD Modeli Formatı (<2tr>, <2en>, <2de> vb. - 419 Dil)
            if ("madlad" in name_lower or self.model_family == "madlad") and self.sp is not None:
                prefix_code = resolve_madlad_prefix(self.target_lang)
                prefix = f"{prefix_code} "
                full_input = prefix + clean_text
                tokens = self.sp.encode(full_input, out_type=str)
                results = self.translator.translate_batch(
                    [tokens],
                    replace_unknowns=True,
                    **self._decode_kwargs(len(tokens))
                )
                out_tokens = results[0].hypotheses[0]
                out_text = self.sp.decode(out_tokens).strip()
                if out_text.startswith(prefix_code):
                    out_text = out_text.replace(prefix_code, "").strip()
                return self._postprocess(out_text, clean_text)

            # 2. NLLB Modeli Formatı (zho_Hans, eng_Latn ➔ tur_Latn vb. - 200 Dil)
            if "nllb" in name_lower or self.model_family == "nllb":
                nllb_target = resolve_nllb_code(self.target_lang, "tur_Latn")
                if self.hf_tokenizer is not None:
                    # HuggingFace Tokenizer ile NLLB
                    nllb_src = resolve_nllb_code(self.source_lang, "zho_Hans")
                    self.hf_tokenizer.src_lang = nllb_src
                    source_tokens = self.hf_tokenizer.convert_ids_to_tokens(self.hf_tokenizer.encode(clean_text))
                    target_prefix = [nllb_target]
                    results = self.translator.translate_batch(
                        [source_tokens],
                        target_prefix=[target_prefix],
                        **self._decode_kwargs(len(source_tokens))
                    )
                    out_tokens = results[0].hypotheses[0]
                    if target_prefix[0] in out_tokens:
                        out_tokens = [t for t in out_tokens if t not in target_prefix]
                    raw_out = self.hf_tokenizer.decode(self.hf_tokenizer.convert_tokens_to_ids(out_tokens)).strip()
                    return self._postprocess(raw_out, clean_text)
                elif self.sp is not None:
                    tokens = self.sp.encode(clean_text, out_type=str)
                    results = self.translator.translate_batch(
                        [tokens],
                        target_prefix=[[nllb_target]],
                        **self._decode_kwargs(len(tokens))
                    )
                    raw_out = self.sp.decode(results[0].hypotheses[0]).strip()
                    return self._postprocess(raw_out, clean_text)

            # 3. Genel CTranslate2 Modeli (Kullanıcının Özel Modeli / cevirenmodel2.7b)
            if self.sp is not None:
                tokens = self.sp.encode(clean_text, out_type=str)
                results = self.translator.translate_batch(
                    [tokens],
                    **self._decode_kwargs(len(tokens))
                )
                raw_out = self.sp.decode(results[0].hypotheses[0]).strip()
                return self._postprocess(raw_out, clean_text)

            if self.hf_tokenizer is not None:
                source_tokens = self.hf_tokenizer.convert_ids_to_tokens(self.hf_tokenizer.encode(clean_text))
                results = self.translator.translate_batch(
                    [source_tokens],
                    **self._decode_kwargs(len(source_tokens))
                )
                raw_out = self.hf_tokenizer.decode(self.hf_tokenizer.convert_tokens_to_ids(results[0].hypotheses[0])).strip()
                return self._postprocess(raw_out, clean_text)

        return ""

    def unload(self):
        """VRAM ve bellek tamponunu serbest bırakır."""
        with self.lock:
            if self.translator is not None:
                del self.translator
                self.translator = None
            if self.sp is not None:
                del self.sp
                self.sp = None
            if self.hf_tokenizer is not None:
                del self.hf_tokenizer
                self.hf_tokenizer = None
            import gc
            gc.collect()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
