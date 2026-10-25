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
                # Sadece nvidia runtime (cublas, cudnn) temel kütüphanelerini önceden belleğe al (ONNX provider pluginlerini değil!)
                if "nvidia" in pkg:
                    for dll_name in os.listdir(p):
                        if dll_name.lower().endswith(".dll") and not dll_name.startswith("onnxruntime_providers"):
                            dll_path = os.path.join(p, dll_name)
                            try:
                                ctypes.CDLL(dll_path)
                            except Exception:
                                pass
    elif sys.platform.startswith("linux"):
        # Linux virtualenv veya sistem site-packages içindeki nvidia ve sherpa-onnx kütüphanelerini LD_LIBRARY_PATH'e ekle
        site_candidates = [
            os.path.join(sys.prefix, "lib", f"python{sys.version_info.major}.{sys.version_info.minor}", "site-packages"),
            os.path.join(sys.prefix, "lib", "site-packages"),
            os.path.join(sys.prefix, "lib64", "site-packages"),
        ]
        nvidia_dirs = []
        for s_dir in site_candidates:
            if os.path.exists(s_dir):
                for pkg in ["nvidia/cublas/lib", "nvidia/cudnn/lib", "nvidia/cuda_nvrtc/lib", "nvidia/cuda_runtime/lib", "sherpa_onnx/lib"]:
                    p = os.path.join(s_dir, *pkg.split("/"))
                    if os.path.exists(p) and p not in nvidia_dirs:
                        nvidia_dirs.append(p)
        if nvidia_dirs:
            current_ld = os.environ.get("LD_LIBRARY_PATH", "")
            os.environ["LD_LIBRARY_PATH"] = os.pathsep.join(nvidia_dirs + ([current_ld] if current_ld else []))
    _CUDA_INITIALIZED = True

