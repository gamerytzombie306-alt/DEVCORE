---
name: local-model-integrator
description: Run and integrate local/open-weight models - hardware sizing, quantization, serving, structured output, tool calling and fallbacks. Use when choosing a local model, when RAM/VRAM is the limit, or when an app must work offline.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/modes: [AI_ENGINEERING]
---

# Local Model Integrator

Local inference is a **hardware budget problem**. Pick the quantisation and context that fit, then verify the model can actually follow your schema.

## When to use this skill

- An app must run offline or keep data on-device.
- Choosing between model sizes for a phone, laptop or server.
- A local model produces malformed JSON or ignores tools.
- Latency or memory is unacceptable.

## Required inputs

1. Target hardware: device, RAM/VRAM, CPU/GPU/NPU, OS.
2. Task type: chat, classification, extraction, code, embeddings, vision.
3. Quality bar: an eval set with expected outputs.
4. Privacy constraints and whether weights may be downloaded.
5. Latency and concurrency targets.

## Sizing rules

```
weights_GB      ≈ params_B × bytes_per_param
kv_cache_GB     ≈ 2 × layers × heads_kv × head_dim × ctx × batch × bytes
total           ≈ weights + kv_cache + overhead (~1-2 GB)
bytes_per_param: fp16=2, q8=1, q4=0.5 (q4_k_m ≈ 0.55)
```

Rules of thumb:
- Leave 25-30% RAM headroom for the OS and the app.
- Context is not free: doubling context can add GBs of KV cache.
- CPU-only: expect a few tokens/s for 7B q4 on modern laptops; measure.
- Phone: prefer 1-3B q4 or a remote fallback.

## Workflow

### 1. Define the task and the eval

```json
[{"in": "...", "must": {"json": true, "fields": ["name","risk"]}, "gold": "..."}]
```

20-100 examples. A model that "feels good" but fails 30% of the eval is not ready.

### 2. Shortlist models by licence and size

Check the model card: licence (commercial use allowed?), architecture, context,
tool-calling support, languages, known refusal behaviour. Keep a table:

| Model | Params | Quant | Licence | Tools | Eval score | Latency |
| --- | --- | --- | --- | --- | --- | --- |

### 3. Choose the runtime

| Runtime | Best for |
| --- | --- |
| llama.cpp / Ollama | CPU + consumer GPU, GGUF, easy |
| vLLM / SGLang | server GPU, batching, high throughput |
| MLX | Apple silicon |
| ONNX Runtime / MNN / llama.cpp | mobile/edge |
| transformers | research, custom pipelines |

### 4. Quantize and validate

Quantisation can break structured output and arithmetic. Test q8, q5, q4 on the eval:

```
quality_delta = score(q4) - score(fp16)
speedup       = latency(fp16) / latency(q4)
accept q4 only if quality_delta < agreed tolerance (e.g. 3 points)
```

Use K-quants (`q4_k_m`) over legacy quants where supported.

### 5. Serve with a stable interface

```bash
# llama.cpp server example
./llama-server -m model-q4_k_m.gguf --ctx-size 8192 --port 8080 --jinja
```

```bash
curl -s localhost:8080/v1/chat/completions -H 'content-type: application/json' -d '{
  "messages":[{"role":"user","content":"Return JSON {name,risk} for: ..."}],
  "response_format":{"type":"json_object"},
  "temperature":0
}'
```

Set `temperature=0` for extraction. Validate JSON with a schema and repair or retry with the error appended (max 2 retries).

### 6. Tool calling

Small models often emit malformed tool calls. Mitigate:
- Simple, few tools with short schemas.
- Few-shot one correct call in the system prompt.
- Parse leniently, validate strictly, retry with the parse error.
- Fallback: a ReAct-style text protocol if native tool calling is unreliable.

### 7. Add fallbacks

```
local small model -> local bigger model -> remote API (if allowed)
```
Fallback triggers: timeout, invalid output twice, context overflow, unsupported tool.
Never fall back silently when privacy constraints forbid remote.

### 8. Operate

- Pin the model file hash; record the runtime version.
- Watch memory (RSS/VRAM), tokens/s, queue depth, error rate.
- Cap context per request; reject oversized inputs early.
- Unload idle models if memory is shared with the app.

## Expected outputs

- Hardware sizing table with measured headroom.
- Model shortlist with licences and eval scores.
- Quantisation decision with quality delta.
- A serving command and API contract.
- Structured-output validation and retry logic.
- Fallback policy.
- Ops metrics and limits.

## Quality checklist

- [ ] Model licence permits the intended use.
- [ ] Memory fits with 25%+ headroom.
- [ ] Eval run at each quantisation level.
- [ ] Structured output validated by schema.
- [ ] Tool-calling tested for malformed output.
- [ ] Fallback respects privacy constraints.
- [ ] Model hash and runtime version pinned.
- [ ] Latency measured on the target device.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| fp16 on a small device | OOM | q4/q5 |
| Huge context | OOM / slow | request-level cap |
| q4 without eval | silent quality loss | compare on eval |
| Trusting tool calls | broken actions | validate + retry |
| Silent remote fallback | data leaves device | explicit policy |
| Unpinned weights | non-reproducible | hash + version |

## Verification requirements

- Run the eval on the target hardware.
- Confirm peak memory under load, not at idle.
- Confirm offline mode works with networking disabled.

## References

- `../../../references/local-model-sizing.md`
- `ai-evaluation-engineer`, `ai-agent-engineer`.
