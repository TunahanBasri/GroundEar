"""
CTranslate2 INT8 & HuggingFace NLLB-200 Doğrudan Çeviri Motoru.
Ultra-hızlı, sıfır pivot, 100% Çevrimdışı ve VRAM dostu.
Windows & Linux (CachyOS) üzerinde saf çalışır — torch opsiyoneldir.
"""
import os
import sys
import threading
from typing import Dict, Any, Optional
from groundear.drivers.mt.base_mt import BaseTranslator

# Opsiyonel bağımlılıklar — Linux'ta torch veya cleaner olmayabilir
try:
    from groundear.plugins.cleaner import clean_llm_translation, apply_anime_glossary
    HAS_CLEANER = True
except ImportError:
    HAS_CLEANER = False

try:
    from groundear.utils.cuda_setup import setup_cuda_dlls
    setup_cuda_dlls()
except (ImportError, Exception):
    pass

try:
    import ctranslate2
    HAS_CTRANSLATE2 = True
except ImportError:
    HAS_CTRANSLATE2 = False

try:
    from transformers import AutoTokenizer
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

try:
    if HAS_TRANSFORMERS:
        from transformers import AutoModelForSeq2SeqLM
        HAS_HF_MODEL = True
    else:
        HAS_HF_MODEL = False
except ImportError:
    HAS_HF_MODEL = False


def release_cuda_vram():
    """CUDA OOM sonrasi asili kalan GPU VRAM tahsislerini sifirlar ve isletim sistemine iade eder."""
    import gc
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()
    except Exception:
        pass
    try:
        import ctypes
        for lib in ("libcudart.so", "libcudart.so.12", "libcudart.so.11.0", "cudart64_12.dll", "cudart64_110.dll"):
            try:
                cdll = ctypes.CDLL(lib)
                cdll.cudaDeviceReset()
                print("[MT-NLLB] CUDA bellegi tamamen sifirlandi (VRAM iade edildi).")
                return
            except Exception:
                continue
    except Exception:
        pass


def ensure_nllb_13b_model(models_dir: str) -> Optional[str]:
    """RTX 3050 Ti (4GB) icin en ideal NLLB 1.3B INT8 modelini temin eder."""
    candidate_mt = os.path.join(models_dir, "mt", "nllb_ct2_1.3b")
    candidate_root = os.path.join(models_dir, "nllb_ct2_1.3b")
    path_13b = candidate_mt if os.path.exists(candidate_mt) else candidate_root
    model_bin = os.path.join(path_13b, "model.bin")

    if os.path.exists(model_bin) and os.path.getsize(model_bin) > 1000000000:
        print(f"[MT-NLLB] NLLB 1.3B modeli yerel diskte hazir: {path_13b}")
        return path_13b

    print("\n" + "=" * 68)
    print("  [GroundEar] NLLB 3.3B 4GB VRAM'e sigmadi (OOM)!")
    print("  RTX 3050 Ti icin NLLB-200 1.3B INT8 modeli indiriliyor...")
    print("  (Sadece ~1.3 GB, 4GB VRAM'e cok rahat sigar ve ~60ms hizinda cevirir)")
    print("=" * 68 + "\n")

    os.makedirs(path_13b, exist_ok=True)

    try:
        from huggingface_hub import snapshot_download
        snapshot_download(
            repo_id="OpenNMT/nllb-200-distilled-1.3B-ct2-int8",
            local_dir=path_13b,
            resume_download=True
        )
        if os.path.exists(model_bin) and os.path.getsize(model_bin) > 1000000000:
            print("[+] NLLB 1.3B modeli basariyla indirildi!")
            return path_13b
    except Exception as e:
        print(f"[*] snapshot_download hatasi: {e}, dogrudan indirme deneniyor...")

    files = [
        "config.json",
        "shared_vocabulary.json",
        "special_tokens_map.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "model.bin"
    ]
    try:
        from huggingface_hub import hf_hub_download
        for fname in files:
            print(f"[*] 1.3B indiriliyor: {fname}...")
            hf_hub_download(
                repo_id="OpenNMT/nllb-200-distilled-1.3B-ct2-int8",
                filename=fname,
                local_dir=path_13b
            )
        if os.path.exists(model_bin) and os.path.getsize(model_bin) > 1000000000:
            print("[+] NLLB 1.3B modeli basariyla indirildi!")
            return path_13b
    except Exception as e2:
        print(f"[!] 1.3B modeli indirilemedi: {e2}")

    return None


class NLLBTranslator(BaseTranslator):
    """
    Dogrudan Cince -> Turkce ceviri yapan, 100% Cevrimdisi Seq2Seq NMT motoru.
    CTranslate2 INT8 (oncelikli) veya HuggingFace PyTorch FP16 (yedek) kullanir.
    """

    def __init__(
        self,
        source_lang: str = "zho_Hans",
        target_lang: str = "tur_Latn",
        model_variant: str = "3.3b",
        config: Dict[str, Any] = None,
        mode: Optional[str] = None
    ):
        super().__init__(source_lang, target_lang, config)

        # CUDA donanim kontrolu — CTranslate2 uzerinden
        self.device = "cpu"
        if HAS_CTRANSLATE2:
            try:
                if ctranslate2.get_cuda_device_count() > 0:
                    self.device = "cuda"
            except Exception:
                pass

        self.model_variant = model_variant
        self.mode = mode or self.config.get("translation", {}).get("mode", "direct")

        # Dil kodlarini NLLB (FLORES-200) standartlarina normalize et
        lang_map = {
            "zh": "zho_Hans", "chinese": "zho_Hans",
            "tr": "tur_Latn", "turkish": "tur_Latn",
            "en": "eng_Latn", "english": "eng_Latn"
        }
        self.source_lang = lang_map.get(self.source_lang.lower(), self.source_lang)
        self.target_lang = lang_map.get(self.target_lang.lower(), self.target_lang)

        if "3.3b" in model_variant.lower():
            self.model_name = "facebook/nllb-200-3.3B"
            self.ct_subfolder = "nllb_ct2_3.3b"
            display_name = "NLLB-200 3.3B Ultra (~3.1GB VRAM, ~250ms)"
        elif "1.3b" in model_variant.lower():
            self.model_name = "facebook/nllb-200-distilled-1.3B"
            self.ct_subfolder = "nllb_ct2_1.3b"
            display_name = "NLLB-200 1.3B Pro (~1.5GB VRAM, ~65ms)"
        else:
            self.model_name = "facebook/nllb-200-distilled-600M"
            self.ct_subfolder = "nllb_ct2_600m"
            display_name = "NLLB-200 600M (~650MB VRAM, ~35ms)"

        self.ct_translator = None
        self.hf_model = None
        self.tokenizer = None
        self.translate_lock = threading.Lock()

        print(f"[MT-NLLB] Cevrimdisi {display_name} Baslatiliyor (Aygit: {self.device})...")

        # 1. Oncelik: Varsa yerel CTranslate2 INT8 modelini ara
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
        possible_paths = [
            os.path.join(repo_root, "models", "mt", self.ct_subfolder),
            os.path.join(repo_root, "models", self.ct_subfolder),
            os.path.join(repo_root, "models", "mt", "nllb_ct2_3.3b"),
            os.path.join(repo_root, "models", "nllb_ct2_3.3b"),
            os.path.join(repo_root, "models", "mt", "nllb_ct2_1.3b"),
            os.path.join(repo_root, "models", "nllb_ct2_1.3b"),
            os.path.join(repo_root, "models", "mt", "nllb_ct2"),
            os.path.join(repo_root, "models", "nllb_ct2"),
        ]
        target_ct_path = None
        for p in possible_paths:
            if os.path.exists(p):
                target_ct_path = p
                break

        if HAS_CTRANSLATE2 and target_ct_path:
            loaded = False
            last_err = None

            # 1. Adim: Hedef modeli (3.3B) dogrudan 'int8' ile CUDA'da dene
            if self.device == "cuda":
                try:
                    print(f"[MT-NLLB] {self.model_variant.upper()} CUDA INT8 olarak deneniyor...")
                    self.ct_translator = ctranslate2.Translator(
                        target_ct_path,
                        device="cuda",
                        device_index=0,
                        compute_type="int8",
                        inter_threads=1,
                        intra_threads=1
                    )
                    self.device = "cuda"
                    print(f"[MT-NLLB] CTranslate2 {self.model_variant.upper()} GPU'ya (CUDA INT8) BASARIYLA yuklendi!")
                    loaded = True
                except Exception as e:
                    last_err = e
                    print(f"[MT-NLLB Uyari] {self.model_variant.upper()} CUDA'ya sigmadi (VRAM yetersiz): {e}")
                    release_cuda_vram()

            # 2. Adim: 3.3B CUDA'ya sigmadiysa -> Asla 20 saniye CPU'ya gecme! 1.3B modelini devreye al!
            if not loaded and self.device == "cuda":
                models_dir = os.path.join(repo_root, "models")
                path_13b = ensure_nllb_13b_model(models_dir)
                if path_13b and os.path.exists(os.path.join(path_13b, "model.bin")):
                    try:
                        print("[MT-NLLB] NLLB 1.3B INT8 GPU'ya (CUDA) yukleniyor...")
                        self.ct_translator = ctranslate2.Translator(
                            path_13b,
                            device="cuda",
                            device_index=0,
                            compute_type="int8",
                            inter_threads=1,
                            intra_threads=1
                        )
                        self.device = "cuda"
                        self.model_variant = "1.3b"
                        self.model_name = "facebook/nllb-200-distilled-1.3B"
                        target_ct_path = path_13b
                        print("[MT-NLLB] CTranslate2 NLLB 1.3B GPU'ya (CUDA INT8) BASARIYLA yuklendi! (~60ms canli ceviri)")
                        loaded = True
                    except Exception as e2:
                        last_err = e2
                        print(f"[MT-NLLB Hata] 1.3B CUDA denemesi de basarisiz: {e2}")
                        release_cuda_vram()

            # 3. Adim: Son care (CUDA donanimi yoksa) -> CPU modu
            if not loaded:
                print(f"[MT-NLLB] GPU kullanilamadigi icin CPU moduna geciliyor...")
                try:
                    self.ct_translator = ctranslate2.Translator(
                        target_ct_path,
                        device="cpu",
                        device_index=0,
                        compute_type="int8",
                        inter_threads=1,
                        intra_threads=6
                    )
                    self.device = "cpu"
                    print(f"[MT-NLLB] CTranslate2 motoru CPU uzerinde yuklendi.")
                    loaded = True
                except Exception as e3:
                    last_err = e3

            if loaded:
                if HAS_TRANSFORMERS:
                    try:
                        self.tokenizer = AutoTokenizer.from_pretrained(
                            target_ct_path, src_lang=self.source_lang, local_files_only=True
                        )
                    except Exception:
                        try:
                            self.tokenizer = AutoTokenizer.from_pretrained(
                                self.model_name, src_lang=self.source_lang, local_files_only=True
                            )
                        except Exception:
                            self.tokenizer = AutoTokenizer.from_pretrained(
                                self.model_name, src_lang=self.source_lang
                            )
                return
            else:
                print(f"[MT-NLLB Critical] CTranslate2 modeli hiçbir konfigürasyonda yüklenemedi: {last_err}")
                return

        # 2. Öncelik: HuggingFace Transformers PyTorch FP16 motoru (sadece torch varsa)
        if HAS_TORCH and HAS_HF_MODEL and HAS_TRANSFORMERS:
            try:
                try:
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        self.model_name, src_lang=self.source_lang, local_files_only=True
                    )
                except Exception:
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        self.model_name, src_lang=self.source_lang
                    )

                hf_device = "cuda" if (self.device == "cuda" and torch.cuda.is_available()) else "cpu"
                torch_dtype = torch.float16 if hf_device == "cuda" else torch.float32
                try:
                    self.hf_model = AutoModelForSeq2SeqLM.from_pretrained(
                        self.model_name,
                        dtype=torch_dtype,
                        local_files_only=True
                    ).to(hf_device)
                except Exception:
                    self.hf_model = AutoModelForSeq2SeqLM.from_pretrained(
                        self.model_name,
                        dtype=torch_dtype
                    ).to(hf_device)

                self.hf_model.eval()
                print(f"[MT-NLLB] Transformers {self.model_name} ({torch_dtype}) başarıyla yüklendi!")
            except Exception as e:
                print(f"[MT-NLLB Error] Model yüklenemedi ({self.model_name}): {e}")

    def unload(self):
        """Motoru bellekten ve VRAM'den tamamen tahliye eder."""
        with self.translate_lock:
            self.ct_translator = None
            self.hf_model = None
            self.tokenizer = None
            import gc
            gc.collect()
            if HAS_TORCH and torch.cuda.is_available():
                torch.cuda.empty_cache()
            print("[MT-NLLB] NLLB motoru bellekten tahliye edildi.")

    def _postprocess(self, text: str, source_text: str = "") -> str:
        """Çeviri sonrası temizlik — cleaner varsa uygula, yoksa ham metin döndür."""
        if HAS_CLEANER:
            return apply_anime_glossary(clean_llm_translation(text, source_text))
        return text.strip()

    def translate(self, text: str) -> str:
        """Çince metni doğrudan akıcı Türkçeye çevirir (İzlek-Güvenli)."""
        if not text or not text.strip():
            return ""

        text = text.strip()

        with self.translate_lock:
            # CTranslate2 Çıkarımı
            if self.ct_translator is not None and self.tokenizer is not None:
                try:
                    # 1. Akıcı Pivot Modu (Çince -> İngilizce -> Türkçe)
                    if self.mode == "pivot" and self.source_lang != "tur_Latn":
                        try:
                            # Aşama 1: Çince -> İngilizce
                            self.tokenizer.src_lang = self.source_lang
                            zh_tokens = self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(text))
                            res_en = self.ct_translator.translate_batch(
                                [zh_tokens],
                                target_prefix=[["eng_Latn"]],
                                beam_size=2,
                                max_decoding_length=80
                            )
                            en_toks = res_en[0].hypotheses[0]
                            if en_toks and en_toks[0] == "eng_Latn":
                                en_toks = en_toks[1:]
                            en_text = self.tokenizer.decode(self.tokenizer.convert_tokens_to_ids(en_toks)).strip()

                            # Aşama 2: İngilizce -> Türkçe
                            self.tokenizer.src_lang = "eng_Latn"
                            en_src_tokens = self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(en_text))
                            res_tr = self.ct_translator.translate_batch(
                                [en_src_tokens],
                                target_prefix=[["tur_Latn"]],
                                beam_size=2,
                                max_decoding_length=80
                            )
                            tr_toks = res_tr[0].hypotheses[0]
                            if tr_toks and tr_toks[0] == "tur_Latn":
                                tr_toks = tr_toks[1:]
                            tr_text = self.tokenizer.decode(self.tokenizer.convert_tokens_to_ids(tr_toks)).strip()
                            return self._postprocess(tr_text)
                        finally:
                            self.tokenizer.src_lang = self.source_lang

                    # 2. Doğrudan Mod (Çince -> Türkçe) — KRİTİK: encode() + convert_ids_to_tokens()
                    self.tokenizer.src_lang = self.source_lang
                    source_tokens = self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(text))
                    target_prefix = [self.target_lang]

                    active_beam = 2 if self.device == "cuda" else 1
                    results = self.ct_translator.translate_batch(
                        [source_tokens],
                        target_prefix=[target_prefix],
                        beam_size=active_beam,
                        repetition_penalty=1.1,
                        max_decoding_length=64,
                        replace_unknowns=True
                    )
                    target_tokens = results[0].hypotheses[0]
                    if target_tokens and target_tokens[0] == self.target_lang:
                        target_tokens = target_tokens[1:]

                    token_ids = self.tokenizer.convert_tokens_to_ids(target_tokens)
                    raw_tr = self.tokenizer.decode(token_ids, skip_special_tokens=True).strip()
                    return self._postprocess(raw_tr, text)
                except Exception as e:
                    print(f"[MT-NLLB Error] CTranslate2 çeviri hatası: {e}")

        # Transformers PyTorch Çıkarımı (sadece torch varsa)
        if HAS_TORCH and self.hf_model is not None and self.tokenizer is not None:
            try:
                with torch.inference_mode():
                    inputs = self.tokenizer(text, return_tensors="pt").to(self.device)

                    forced_bos_token_id = None
                    if hasattr(self.tokenizer, "convert_tokens_to_ids"):
                        forced_bos_token_id = self.tokenizer.convert_tokens_to_ids(self.target_lang)
                    elif hasattr(self.tokenizer, "lang_code_to_id"):
                        forced_bos_token_id = self.tokenizer.lang_code_to_id.get(self.target_lang)

                    gen_kwargs = {
                        "max_length": 64,
                        "num_beams": 1,
                        "do_sample": False
                    }
                    if forced_bos_token_id is not None:
                        gen_kwargs["forced_bos_token_id"] = forced_bos_token_id

                    generated_tokens = self.hf_model.generate(
                        **inputs,
                        **gen_kwargs
                    )
                    raw_tr = self.tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]
                    return self._postprocess(raw_tr, text)
            except Exception as e:
                print(f"[MT-NLLB Error] PyTorch NLLB çeviri hatası: {e}")

        return ""


# Modüler uyumluluk için alias
NLLBMachineTranslator = NLLBTranslator
