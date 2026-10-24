"""
Windows CUDA ve cuDNN DLL Yollarını Yükleme Yardımcısı.
teknikanaliz.md Kural 4 (DRY Standartı): Tek merkezden CUDA DLL yönetimi.
"""
import os
import sys

_CUDA_INITIALIZED = False

def setup_cuda_dlls():
    """Windows sanal ortamındaki NVIDIA CUDA/cuDNN DLL yollarını işletim sistemi arama yoluna ekler."""
    global _CUDA_INITIALIZED
    if _CUDA_INITIALIZED:
        return
    
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        for cand in [getattr(sys, "_MEIPASS", ""), exe_dir, os.path.join(exe_dir, "_internal")]:
            if cand and os.path.exists(cand):
                try:
                    os.add_dll_directory(cand)
                    os.environ["PATH"] = cand + os.pathsep + os.environ["PATH"]
                except Exception:
                    pass
        _CUDA_INITIALIZED = True
        return

    if sys.platform == "win32":
        import ctypes
        site_packages = os.path.join(sys.prefix, "Lib", "site-packages")
        for pkg in ["nvidia/cublas/bin", "nvidia/cudnn/bin", "nvidia/cuda_nvrtc/bin", "nvidia/cuda_runtime/bin", "nvidia/cufft/bin", "sherpa_onnx/lib"]:
            p = os.path.join(site_packages, *pkg.split("/"))
            if os.path.exists(p):
                try:
                    os.add_dll_directory(p)
                    os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
                except Exception:
                    pass
                # CTranslate2 ve Torch C++ runtime için kritik DLL'leri önceden belleğe al
                for dll_name in os.listdir(p):
                    if dll_name.lower().endswith(".dll"):
                        dll_path = os.path.join(p, dll_name)
                        try:
                            ctypes.CDLL(dll_path)
                        except Exception:
                            pass
    _CUDA_INITIALIZED = True

