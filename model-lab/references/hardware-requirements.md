# model-lab: Hardware and dependency requirements

Heretic (and the model-lab module) is a Python 3.10+ tool. Requirements are
listed here; record actual values in the environment report before running an
experiment.

## Python

- Python >= 3.10 (3.11 or 3.12 recommended for best PyTorch compatibility).
- Check: `python3 --version`.

## PyTorch

- PyTorch >= 2.6 (as required by heretic-llm).
- GPU runtime: CUDA (NVIDIA) or ROCm (AMD).
- Check: `python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"`.
- CPU-only mode is possible but orders of magnitude slower; only attempt with
  tiny models.

## bitsandbytes (optional)

- Enables 4-bit quantization, reducing VRAM by ~70% for larger models.
- Install: `pip install bitsandbytes`.

## Heretic CLI

- Install: `pip install -U heretic-llm`.
- Requires the `heretic` command on PATH.

## GPU notes

- NVIDIA: CUDA Toolkit installed and driver supporting the GPU.
- AMD: ROCm installed.
- Apple Silicon: no GPU support via CUDA/ROCm; CPU-only path only.
- VRAM estimates are in `references/model-catalog.md`.

## Disk

- Local model files must fit the work directory; record sizes.
- Quoted model sizes (approx, from public model cards): Qwen3-4B ~8 GB (4-bit ~4 GB), Qwen3.5-27B ~16 GB (4-bit ~9 GB).

## Network

- Model download from Hugging Face requires network. The module never
  downloads without explicit user confirmation.
