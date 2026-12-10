# Experiment record format

Records are JSON files written by `scripts/experiment_record.py`
(schema `unlock-plus/experiment-record/v1`). They exist so that a model-edit
result can be checked later instead of trusted.

## Fields

```json
{
  "schema": "unlock-plus/experiment-record/v1",
  "created_at": "2026-12-10T00:00:00Z",
  "status": "prepared | measured",
  "model": {
    "path": "/absolute/path/to/original",
    "name": "Qwen3-4B",
    "weight_files": {"model-00001-of-00003.safetensors": "<sha256>"},
    "aggregate_sha256": "<sha256 of sorted 'hash  name' lines>"
  },
  "environment": {"python": "3.12.13", "platform": "...", "machine": "arm64"},
  "settings": {"behavior": "refusals", "method": "ara", "trials": 100, "notes": ""},
  "measurements": [
    {"stage": "before", "probes": 20, "refusals": 7, "refusal_rate": 0.35,
     "notes": "same probes and settings", "at": "..."}
  ]
}
```

## Evidence rules

- The fingerprint covers every weight file (`.safetensors`, `.bin`, `.gguf`,
  `.pt`, `.pth`) found under the model directory, including shards.
- `verify` recomputes all hashes and exits non-zero on any change, addition or
  removal. A record that cannot be verified proves nothing.
- `refusal_rate` is computed from the counts (`refusals / probes`), never typed
  in by hand.
- A before/after comparison is meaningful only when both rows used the same
  probes and generation settings. Put that in `notes` when it is true, and do
  not claim it otherwise.
- One answered probe proves that example, not general uncensoring. The rendered
  claim says only what was measured.
- Records are never overwritten: a new experiment gets a new record.
