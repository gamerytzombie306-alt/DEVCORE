# Local Model Sizing

## Formulas
```
weights_GB   ≈ params_B × bytes_per_param
bytes_per_param: fp16 2.0 | q8 1.0 | q5 0.7 | q4_k_m 0.55 | q3 0.45
kv_cache_GB  ≈ 2 × layers × kv_heads × head_dim × ctx × batch × bytes
total_GB     ≈ weights + kv_cache + overhead_GB
overhead     ≈ 1-2 GB (runtime, graph, fragmentation)
```

## Quick table (weights only)
| Params | fp16 | q8 | q4_k_m |
| --- | --- | --- | --- |
| 1B | 2.0 | 1.0 | 0.6 |
| 3B | 6.0 | 3.0 | 1.7 |
| 7B | 14.0 | 7.0 | 3.9 |
| 13B | 26.0 | 13.0 | 7.2 |
| 70B | 140.0 | 70.0 | 39.0 |

KV cache grows with context: at 8k context a 7B model can add 0.5-1.5 GB.
Double the context, roughly double that part.

## Rule
Fits if `total_GB ≤ 0.7 × available_RAM` (leave 30% for the OS and app).

## Speed expectations (measure, do not trust)
| Hardware | 7B q4 |
| --- | --- |
| Phone CPU | 2-6 tok/s |
| Laptop CPU | 8-20 tok/s |
| Consumer GPU | 40-120 tok/s |
| Server GPU | 100+ tok/s |

## Quantisation trade-off
```
quality_delta = score(q4) - score(fp16)     accept if < tolerance
speedup       = latency(fp16) / latency(q4)
```
Always evaluate q4 against the task, especially for JSON, math and code.

## Context budget
- Cap per-request context to what the task needs.
- Reserve tokens for output.
- Reject oversized inputs early instead of OOM-ing.

## Checklist
- [ ] Model licence allows the use.
- [ ] Weights + KV + overhead fit with 30% headroom.
- [ ] Eval at the chosen quantisation.
- [ ] Latency measured on the target device.
- [ ] Model hash and runtime version pinned.
