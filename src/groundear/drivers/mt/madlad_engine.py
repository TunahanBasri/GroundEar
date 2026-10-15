"""
GroundEar Google MADLAD-400 3B (CTranslate2 INT8) Sürücüsü
Doğrudan 419+ Dilli T5 Çeviri Mimarisi (NVIDIA CUDA / CPU)
teknikanaliz.md Kural 1, 2 & 3: Bellek Koruma, Soketsiz C++ Çıkarımı ve Anti-Hype.
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional, List

# CUDA DLL yollarını ekle
try:
    from groundear.utils.cuda_setup import setup_cuda_dlls
    setup_cuda_dlls()
except ImportError:
    pass

import ctranslate2
import sentencepiece as spm
from groundear.drivers.mt.base_mt import BaseTranslator

class MADLAD400Translator(BaseTranslator):
    """
    Google MADLAD-400 3B INT8 Doğrudan Çeviri Motoru (CTranslate2).
    419+ dil, sıfır pivot, doğrudan Çince -> Türkçe çıkarım.
    """

    def __init__(
        self,
        source_lang: str = "zh",
        target_lang: str = "tr",
        model_dir: Optional[str] = None,
        config: Dict[str, Any] = None,
        beam_size: int = 2,
        repetition_penalty: float = 1.2,
        compute_type: str = "default",
        inter_threads: int = 1,
        intra_threads: int = 4
    ):
        super().__init__(source_lang, target_lang, config)
        
        if model_dir is None:
            possible_dirs = [
                Path(__file__).resolve().parents[3] / "models" / "mt" / "madlad400_3b_ct2",
                Path(__file__).resolve().parents[3] / "models" / "madlad400_3b_ct2",
                Path(__file__).resolve().parents[4] / "models" / "mt" / "madlad400_3b_ct2",
                Path(__file__).resolve().parents[4] / "models" / "madlad400_3b_ct2",
                Path.cwd() / "models" / "mt" / "madlad400_3b_ct2",
                Path.cwd() / "models" / "madlad400_3b_ct2",
            ]
            model_dir = next((str(p) for p in possible_dirs if p.exists()), str(possible_dirs[0]))
            
        self.model_dir = Path(model_dir)
        self.beam_size = beam_size
        self.repetition_penalty = repetition_penalty
        
        # Eksikse model.bin kontrolü
        model_bin = self.model_dir / "model.bin"
        if not model_bin.exists() or model_bin.stat().st_size < 1000000000:
            print("[*] MADLAD-400 3B modeli eksik, HuggingFace'den indiriliyor...")
            try:
                from huggingface_hub import snapshot_download
                snapshot_download(
                    repo_id="michaelfeil/ct2fast-madlad400-3b-mt",
                    local_dir=str(self.model_dir),
                    resume_download=True
                )
            except Exception as e:
                print(f"[!] MADLAD indirme hatası: {e}")

        # Donanım aygıtı seçimi
        self.device = "cpu"
        try:
            if ctranslate2.get_cuda_device_count() > 0:
                self.device = "cuda"
        except Exception:
            pass

        if compute_type == "default" or not compute_type:
            compute_type = "int8"
            
        sp_path = self.model_dir / "sentencepiece.model"
        if not sp_path.exists():
            sp_path = self.model_dir / "spiece.model"
            
        if not sp_path.exists():
            raise FileNotFoundError(f"SentencePiece modeli bulunamadı: {self.model_dir}")
            
        print(f"[MADLAD-400] Tokenizer yükleniyor: {sp_path.name}")
        self.sp = spm.SentencePieceProcessor()
        self.sp.load(str(sp_path))
        
        print(f"[MADLAD-400] Model VRAM/RAM'e alınıyor (Aygıt: {self.device}, Tip: {compute_type})...")
        t0 = time.time()
        self.translator = ctranslate2.Translator(
            str(self.model_dir),
            device=self.device,
            device_index=0,
            compute_type=compute_type,
            inter_threads=inter_threads,
            intra_threads=intra_threads,
        )
        print(f"[MADLAD-400] CTranslate2 motoru hazır ({time.time()-t0:.2f}s)!")

    def translate(self, text: str) -> str:
        """
        Girdi Çince metni doğrudan Türkçeye çevirir.
        """
        if not text or not text.strip():
            return ""
            
        # MADLAD-400 prompt kuralı: <2tr> Çince_metin
        prefix = f"<2{self.target_lang}>"
        input_text = f"{prefix} {text.strip()}"
        
        tokens = self.sp.encode_as_pieces(input_text)
        
        results = self.translator.translate_batch(
            [tokens],
            beam_size=self.beam_size,
            repetition_penalty=self.repetition_penalty,
            max_decoding_length=64,
            replace_unknowns=True,
        )
        
        out_tokens = results[0].hypotheses[0]
        # Eğer başta dil etiketi varsa temizle
        if out_tokens and out_tokens[0].startswith("<2"):
            out_tokens = out_tokens[1:]
            
        translated = self.sp.decode_pieces(out_tokens).strip()
        return translated

    def translate_batch(self, texts: List[str]) -> List[str]:
        if not texts:
            return []
        prefix = f"<2{self.target_lang}>"
        batch_tokens = [self.sp.encode_as_pieces(f"{prefix} {t.strip()}") for t in texts]
        results = self.translator.translate_batch(
            batch_tokens,
            beam_size=self.beam_size,
            repetition_penalty=self.repetition_penalty,
            max_decoding_length=64,
            replace_unknowns=True
        )
        outputs = []
        for r in results:
            tokens = r.hypotheses[0]
            if tokens and tokens[0].startswith("<2"):
                tokens = tokens[1:]
            outputs.append(self.sp.decode_pieces(tokens).strip())
        return outputs
