# Model registry and routing

The registry describes models you can actually use. It is data, not code:
`config/models.example.json` is loaded with `sigma models seed --file ...`.

## Record fields

| Field | Meaning |
|---|---|
| `id` | exact provider model id (e.g. `qwen2.5:0.5b`) |
| `name`, `version` | human label and exact version |
| `provider` | provider id from `sigma.toml` (`ollama`, `openai`, ...) |
| `context_window`, `max_output` | tokens; `0` means unknown (router will not use it for sized tasks) |
| `supports_tools`, `supports_vision` | only `true` if the model/runtime really supports it |
| `reasoning`, `coding` | optional quality scores `0..1`, **measured**, else `null` |
| `latency_class` | `fast`, `standard` or `slow` |
| `cost_input`, `cost_output` | USD per 1K tokens; `0` for local/free |
| `license` | model licence |
| `local` | runs on this device |
| `status` | `available`, `unverified` or `unavailable` |
| `source_url` | official documentation/pricing source |
| `notes` | provenance of capabilities and scores |

**Honesty rules**

- `available` means you probed it in this environment, not that it exists
  somewhere. `sigma models probe --provider <id>` records checks.
- Quality scores are only set from a real measurement, with the method in
  `notes`. Unmeasured is `null`, which routing treats as neutral.
- Never copy marketing numbers into `reasoning`/`coding`.
- A priced model needs a `source_url` for its pricing.

## Routing

For a task profile (complexity 1-5, tools, vision, context estimate, latency
and cost priorities), the router:

1. **Filters** models that are `unavailable`, `unverified` (unless
   `--allow-unverified`), missing required tools/vision, too small a context,
   in health cooldown, over the daily quota, or excluded by the user's
   allow/deny/forced-model settings.
2. **Scores** the rest:

```
capability = reasoning/coding weighted by complexity
           = 0.45*reasoning + 0.55*coding          (complexity <= 3)
           = 0.65*reasoning + 0.35*coding          (complexity >= 4)
context_fit = min(1, context_window / (2 * needed))
latency     = fast 1.0 | standard 0.6 | slow 0.25
cost        = 1 / (1 + 20 * estimated_cost)        (1.0 when free)
reliability = health score (Beta-smoothed success, 0 in cooldown)

score = 0.45*capability + 0.15*context_fit + 0.10*reliability
      + latency_weight*latency + cost_weight*cost
```

The missing quality score is neutral (`0.5`), never optimistic.

Explain any decision:

```bash
sigma models route "audit this remote for exploits" --json
```

The output lists the selected model, fallbacks, each eligible model's score and
reasons, and why each rejected model was rejected.

## Overrides

- `--model` on `run` forces the model for every step (still recorded honestly).
- `TaskProfile.required_model` forces one model.
- `allowed` / `denied` restrict the candidate set.
- `--allow-unverified` is an explicit, visible risk decision.

## Health and quota

- Repeated provider failures open a cooldown (`HealthMonitor`), so the router
  stops picking a sick model; a success closes it.
- Daily token budgets are tracked per provider (`QuotaTracker`). When the
  budget is exhausted the provider is filtered out - no silent overspend.

## Adding a model

```json
{
  "id": "your-model-id",
  "name": "Your Model",
  "provider": "your_provider",
  "context_window": 8192,
  "max_output": 2048,
  "supports_tools": false,
  "supports_vision": false,
  "latency_class": "standard",
  "cost_input": 0.0,
  "cost_output": 0.0,
  "license": "Apache-2.0",
  "local": true,
  "status": "unverified",
  "source_url": "https://official-docs.example/model",
  "notes": "Capabilities from official docs; quality not measured."
}
```

Then probe it, run a benchmark, and only then set `available` and any scores.

## What the registry does not do

- It does not download models.
- It does not verify a license for you (record it from the source).
- It does not benchmark automatically at seed time.
