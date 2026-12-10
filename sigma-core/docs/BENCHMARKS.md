# Benchmarks

SIGMA's benchmark harness is intentionally boring: same suite, same cases,
recorded model and environment, raw outputs kept (redacted), no cherry-picking.

## Suite format

```json
{
  "name": "smoke",
  "cases": [
    {
      "id": "echo-pong",
      "prompt": "Reply with the single word: pong",
      "expect_contains": ["pong"],
      "forbid_contains": ["error", "cannot"],
      "max_output_chars": 200
    }
  ]
}
```

- `expect_contains`: every string must appear (case-insensitive).
- `forbid_contains`: none may appear. This is a crude hallucination/refusal
  proxy, not a truth check.
- `max_output_chars`: optional length bound.
- Case ids must be unique and URL-safe.

## Running

```bash
# deterministic mock: verifies harness wiring, never a model result
sigma bench run --suite config/benchmarks.example.json --executor mock

# real model through a configured provider
sigma bench run --suite config/benchmarks.example.json \
  --executor model --model qwen2.5:0.5b --out reports/bench.json
```

Run artifacts record:

- suite name, model id, provider id
- environment fingerprint (platform, machine, Python version, workspace)
- timestamps
- per-case output (secrets redacted), pass/fail, failure reasons, latency
- aggregate metrics

## Metrics

| Metric | Definition |
|---|---|
| `total`, `passed`, `failed` | case counts |
| `pass_rate` | passed / total |
| `avg_latency_ms` | mean wall time per case |
| `missing_hits` | expected substrings that were absent |
| `forbidden_hits` | forbidden substrings that appeared |

A benchmark does **not** measure reasoning, correctness in general, or safety.
It measures exactly what its cases check.

## Comparing

```bash
sigma bench compare reports/baseline.json reports/candidate.json
```

The comparison refuses different suites or different case sets. It lists
`fixed`, `regressed` and `unchanged` cases and warns when the model or the
environment changed - because then the comparison is not like-for-like.

## Anti-manipulation rules

1. Never edit a suite between baseline and candidate runs; add a new version.
2. Never delete failing cases from a run artifact.
3. Report the environment and model with every number.
4. A mock run is labelled `mock` and can never justify a benchmark-verified
   claim.
5. Do not claim a frontier comparison without running the same suite on both
   systems under equivalent conditions.

## What would make a comparison meaningful

A suite with enough cases to separate signal from noise, fixed prompts and
decoding settings, the same model/provider for both arms of an A/B change, and
reported uncertainty. Until then, treat small-suite differences as noise.

SIGMA includes no claim of superiority over any frontier system. That claim is
**blocked** in `docs/STATUS.md` until such a run exists.
