"""
GroundEar Google MADLAD-400 3B (CTranslate2 INT8) Sürücüsü
UniversalCT2Translator üzerinden çalışan ince adaptör (Thin Subclass).
Tüm CTranslate2 yükleme, çıkarım ve temizlik mantığı universal_ct2.py tarafından yönetilir.
"""
from pathlib import Path
from typing import Dict, Any, Optional
from groundear.drivers.mt.universal_ct2 import UniversalCT2Translator


class MADLAD400Translator(UniversalCT2Translator):
    """
    Google MADLAD-400 3B INT8 Doğrudan Çeviri Motoru.
    Geriye dönük tam uyumluluk sağlayan ince UniversalCT2Translator adaptörüdür.
    """

    def __init__(
        self,
        source_lang: str = "zh",
        target_lang: str = "tr",
        model_dir: Optional[str] = None,
        config: Dict[str, Any] = None,
        beam_size: Optional[int] = None,
        repetition_penalty: Optional[float] = None,
        compute_type: str = "default",
        inter_threads: int = 1,
        intra_threads: int = 4
    ):
        target_dir = None
        if model_dir is not None:
            target_dir = Path(model_dir)
        else:
            possible_dirs = [
                Path(__file__).resolve().parents[3] / "models" / "mt" / "madlad400_3b_ct2",
                Path(__file__).resolve().parents[3] / "models" / "madlad400_3b_ct2",
                Path(__file__).resolve().parents[4] / "models" / "mt" / "madlad400_3b_ct2",
                Path(__file__).resolve().parents[4] / "models" / "madlad400_3b_ct2",
                Path.cwd() / "models" / "mt" / "madlad400_3b_ct2",
                Path.cwd() / "models" / "madlad400_3b_ct2",
            ]
            target_dir = next((p for p in possible_dirs if p.exists()), possible_dirs[0])

        super().__init__(
            model_name="madlad400_3b_ct2",
            source_lang=source_lang,
            target_lang=target_lang,
            compute_type=compute_type if compute_type != "default" else "auto",
            config=config,
            model_dir=target_dir,
            beam_size=beam_size,
            repetition_penalty=repetition_penalty,
            model_family="madlad"
        )


