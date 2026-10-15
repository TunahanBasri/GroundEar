# 📊 GroundEar Performance & Scientific Benchmarks

This directory contains automated benchmark scripts, latency evaluations, and accuracy reports under real-world acoustic stress.

## 🎯 Benchmark Objectives

1. **Edge-Hardware Feasibility:** Prove that high-accuracy real-time speech translation is feasible on laptops with entry-level GPUs (e.g., RTX 3050 Ti with a strict 4 GB VRAM budget) without dropping gaming frames.
2. **Acoustic Noise & BGM Resilience:** Compare Whisper, SenseVoice, and Paraformer under loud game sound effects, instrumental soundtrack crescendos, and fast dialogues.
3. **Reproducibility:** Provide scripts so any developer or researcher can reproduce these measurements on their own hardware.

## 📂 Contents

- **`benchmark_report.md`**: Detailed quantitative and qualitative analysis comparing latency, VRAM footprint, and hallucination rates across models.
- **`run_scientific_benchmark.py`**: End-to-end scientific benchmark evaluator testing models against ground truth under dense BGM and clean vocal conditions.
- **`benchmark_models.py`**: Automated timing and latency benchmark script for CTranslate2 and ONNX inference.
- **`benchmark_stt.py`**: Comparative STT transcription evaluator.
- **`karsilastirma_raporu.json`**: Raw machine-readable benchmark latency JSON data.

## 🔬 How to Run Benchmarks Locally

```bash
# Activate your environment
.venv\Scripts\activate   # or source .venv/bin/activate on Linux

# Run latency benchmarks
python docs/benchmarks/benchmark_models.py

# Run full scientific benchmark with audio stress
python docs/benchmarks/run_scientific_benchmark.py
```
