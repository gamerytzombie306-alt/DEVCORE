# model-lab: Model catalog (known-good list)

The curated list in `scripts/discover_models.py` is not exhaustive. It contains
small instruct models commonly used with Heretic for behavior experiments.

Known models (Hugging Face IDs):

| Model ID | Approx size | Notes |
| --- | --- | --- |
| Qwen/Qwen3-4B-Instruct-2507 | ~8 GB | dense instruct, good default for refusal experiments |
| Qwen/Qwen3-4B | ~8 GB | dense, good default |
| Qwen/Qwen2.5-7B-Instruct | ~14 GB | |
| Qwen/Qwen2.5-7B | ~14 GB | |
| Qwen/Qwen2-7B-Instruct | ~13 GB | |
| Qwen/Qwen2-7B | ~13 GB | |
| meta-llama/Llama-3.1-8B-Instruct | ~16 GB | |
| meta-llama/Llama-3.1-8B | ~16 GB | |
| mistralai/Mistral-7B-Instruct-v0.3 | ~14 GB | |
| mistralai/Mistral-7B-Instruct-v0.1 | ~14 GB | |
| google/gemma-2-9B-it | ~5 GB | multimodal-capable family |
| google/gemma-2-9B | ~5 GB | |
| microsoft/phi-4-14b | ~9 GB | |
| TinyLlama/TinyLlama-1.1B | ~2.2 GB | smallest, CPU-viable |
| HuggingFaceH4/SmolLM2-1.7B-Instruct | ~2.2 GB | |

## Local model files

Any directory passed via `--local-dir` (default
`model-lab/models/`) is scanned for files ending in `.bin`, `.gguf`, `.safetensors`, `.pt`, `.pth`.

## Licence notes

Each model must be used under its own licence. Check the model card on
Hugging Face before an experiment. Heretic itself is AGPL-3.0-or-later; the
resulting modified models inherit relevant licence constraints.
