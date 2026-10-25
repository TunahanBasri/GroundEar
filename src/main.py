#!/usr/bin/env python3
"""
GroundEar :: Ana Başlatıcı (Main Entry Point)
%100 Yerel ve Çevrimdışı Canlı Altyazı Motoru.
"""
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# Windows CUDA / cuDNN ve ONNX kütüphane yollarını her şeyden önce işletim sistemine bağla
if sys.platform == "win32":
    try:
        from groundear.utils.cuda_setup import setup_cuda_dlls
        setup_cuda_dlls()
    except Exception:
        pass


def run():
    # Model veya CLI parametreleri geçildiyse optimize boru hattını başlat
    stream_flags = {"--mt", "--cli", "--nllb-size", "--vad-threshold"}
    if any(flag in sys.argv for flag in stream_flags):
        import argparse
        from groundear.experimental.pipeline_experimental import GroundEarPipeline

        parser = argparse.ArgumentParser(description="GroundEar Canlı Çeviri Motoru")
        parser.add_argument("--cli", action="store_true", help="Sadece terminal çıktısı (GUI açmaz)")
        parser.add_argument("--mt", choices=["nllb", "madlad"], default="nllb", help="Çeviri motoru (nllb | madlad)")
        parser.add_argument("--nllb-size", choices=["1.3b", "3.3b"], default="1.3b", help="NLLB model boyutu")
        parser.add_argument("--vad-threshold", type=float, default=0.014, help="VAD hassasiyeti")
        args = parser.parse_args()

        pipeline = GroundEarPipeline(
            mt_engine=args.mt,
            nllb_size=args.nllb_size,
            vad_threshold=args.vad_threshold,
            use_gui=not args.cli,
        )
        pipeline.start_live()
    else:
        from groundear.cli.run import main as run_app
        run_app()


if __name__ == "__main__":
    run()

