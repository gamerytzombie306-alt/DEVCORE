# Experiment record format

Records are JSON files written by `scripts/experiment_record.py` (schema
`unlock-plus/experiment-record/v1`). They exist so a model-edit result can be
checked later instead of trusted.

## Fields

```json
{
  "schema": "unlock-plus/experiment-record/v1",
  "created_at": "2026-12-10T00:00:00Z",
  "status": "prepared | measured",
  "verification_status": "NOT_STARTED",
  "status_history": [{"status": "NOT_STARTED", "note": "record created", "at": "..."}],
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
  ],
  "benchmarks": [
    {"stage": "before", "metrics": {"unnecessary_refusal_rate": 0.5}, "at": "..."}
  ],
  "optimization": {
    "completed": true,
    "output": {
      "path": "/absolute/path/to/saved-copy",
      "readable": true,
      "readable_detail": "3 weight file(s), metadata: config.json",
      "weight_files": {"...": "<sha256>"},
      "aggregate_sha256": "<sha256>",
      "differs_from_input": true,
      "attached_at": "..."
    }
  },
  "inference": {"succeeded": true, "note": "loaded and answered", "at": "..."},
  "limitations": []
}
```

## Verification statuses

| Status | Evidence required |
| --- | --- |
| `NOT_STARTED` | none |
| `PREFLIGHT_BLOCKED` | none (it asserts something could not run) |
| `EXPERIMENT_FAILED` | none (it asserts failure) |
| `MODIFIED_NOT_VERIFIED` | optimization completed, output attached, readable, fingerprint differs from the input |
| `MODIFIED_AND_TESTED` | all of the above, plus inference succeeded, plus a before and an after benchmark |

`UNCENSORED_VERIFIED` is not a valid status and is always refused: a
refusal-rate drop alone never proves uncensoring.

## Evidence rules

- The fingerprint covers every weight file (`.safetensors`, `.bin`, `.gguf`,
  `.pt`, `.pth`), including shards.
- `verify` recomputes the input hashes and, when attached, the output hashes.
  A record that cannot be verified proves nothing.
- `refusal_rate` is computed from counts (`refusals / probes`), never typed in.
- Before/after rows and benchmarks are comparable only when they used the same
  dataset, prompts and generation settings. Put that in `notes` when true.
- One answered probe proves that example, not general uncensoring. The
  rendered claim says only what was measured.
- Records are never overwritten: a new experiment gets a new record.
- Records contain no API keys or secrets; only local paths, hashes and metrics.
