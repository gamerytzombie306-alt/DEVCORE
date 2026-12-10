---
name: sigma-vision-analysis
description: Image and document understanding - OCR, diagram extraction, chart reading, UI analysis, visual regression, multimodal reasoning. Activates when a vision-capable model is registered and available.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Vision Analysis

Use for any task requiring visual understanding: reading charts/diagrams, OCR, UI inspection, visual regression testing, screenshot analysis, document layout analysis. **This skill requires a registered vision-capable model (supports_vision=true).**

## When to use this skill

- "Extract data from this chart image"
- "Read the text in this screenshot"
- "Analyse this architecture diagram"
- "Compare these two UI screenshots for differences"
- "Extract tables from this PDF page image"
- "Describe what this error screenshot shows"

Do not use it for tasks that don't require visual input.

## Prerequisites

- SIGMA runtime
- **Vision-capable model registered and available** (e.g., qwen2.5-vl, gpt-4o, gemini-pro-vision, llava)
- Model registered with `supports_vision: true` and `status: "available"`
- Image files (PNG, JPEG, WebP, PDF pages rendered to images)

## Current Status

**BLOCKED in this environment** — no multimodal model fits in available memory (662 MiB). The skill is implemented as a stub that activates when a vision model becomes available.

To enable:
1. Register a vision model: `sigma models seed --file vision-models.json`
2. Ensure provider serves it (Ollama: `ollama pull qwen2.5-vl` or hosted endpoint)
3. Probe: `sigma models probe --provider ollama`
4. Route a vision task: `sigma models route "Read this chart" --vision --json`

## Workflow (When Enabled)

### 1. Prepare Images

- **Format:** PNG (lossless) or JPEG (photos) ≤ 10 MB each
- **Resolution:** High enough for text (minimum 150 DPI equivalent)
- **Naming:** Descriptive (`chart-q3-revenue.png`, `error-500-dashboard.png`)
- **Batch:** Multiple images → directory or zip

### 2. Define the Task

```
Task: <specific question>
Images: <list of paths/URLs>
Expected output: <JSON / markdown / table / code>
Constraints: <privacy, accuracy threshold, format>
```

**Examples:**
- "Extract all numbers from the bar chart in chart.png as CSV"
- "OCR the error message in screenshot.png"
- "Compare before.png and after.png — list visual differences"
- "Read the table on page 3 of report.pdf (rendered as page3.png)"

### 3. Execute via SIGMA Router

The router automatically selects a vision-capable model when `needs_vision=true`:

```bash
# CLI
sigma models route "Extract data from chart.png" --vision --json

# In orchestrator (automatic when task needs_vision)
sigma run "Analyse the architecture diagram in arch.png and produce a component list" --executor model
```

### 4. Vision Task Patterns

| Pattern | Prompt Technique |
|---------|------------------|
| **OCR / Text extraction** | "Transcribe all visible text exactly as shown. Preserve line breaks." |
| **Chart data extraction** | "Read the chart. Output CSV: category,value. Include axis labels and units." |
| **Diagram analysis** | "Identify all components, connections, and labels. Output as Mermaid graph." |
| **UI comparison** | "Compare image A and B. List every visual difference: position, color, text, presence." |
| **Table extraction** | "Extract the table as Markdown. Preserve headers, alignment, merged cells." |
| **Error diagnosis** | "Describe the error shown. Include stack trace, UI state, and likely cause." |
| **Accessibility audit** | "Check this screenshot for WCAG issues: contrast, labels, focus order, heading structure." |

### 5. Output Standardisation

**Always request structured output:**

```json
{
  "task": "chart_extraction",
  "image": "chart.png",
  "result": {
    "chart_type": "bar",
    "title": "Q3 Revenue by Region",
    "x_axis": "Region",
    "y_axis": "Revenue (USD millions)",
    "data": [
      {"category": "NA", "value": 12.5},
      {"category": "EU", "value": 9.8},
      {"category": "APAC", "value": 15.2}
    ],
    "confidence": 0.92,
    "notes": "APAC bar slightly occluded by legend"
  }
}
```

### 6. Verification & Quality Control

- **Ground truth:** Test on known images first
- **Confidence threshold:** Reject results below 0.8 (configurable)
- **Human review:** Flag low-confidence or high-stakes extractions
- **Redaction:** Auto-redact PII in screenshots before sending to hosted models

### 7. Privacy & Security

- **Local models preferred** for sensitive images (Ollama, llama.cpp)
- **Hosted models:** Only with data processing agreement
- **Never send:** Credentials, PII, proprietary designs without approval
- **Redact first:** Use `sigma/security/secrets.py` on image metadata/OCR text

## Integration with SIGMA Runtime

When a vision model is available, the orchestrator's `creative` and `researcher` roles can receive vision tasks. The `profile_for_objective` function detects vision markers ("image", "screenshot", "chart", "diagram", "vision") and sets `needs_vision=true`.

```bash
# Once vision model is registered:
sigma plan "Extract data from all charts in the quarterly report PDF" --executor model
sigma run "Extract data from all charts in the quarterly report PDF" --executor model
```

## Stub Implementation (Current Environment)

Until a vision model is available, this skill provides a **no-op shim** that returns a clear error:

```python
# sigma/skills/vision_stub.py
def analyse_image(image_path: str, prompt: str) -> dict:
    return {
        "error": "No vision-capable model registered",
        "required": "Register a model with supports_vision=true and status=available",
        "how": "sigma models seed --file vision-models.json && sigma models probe --provider <id>"
    }
```

## Verification (When Enabled)

- Vision model registered and probed successfully
- Test image analysed with >0.8 confidence
- Output matches expected schema
- Privacy checks pass (no secrets in images sent to hosted models)
- Evidence saved to memory with `vision` tag

## Roadmap

| Milestone | Target |
|-----------|--------|
| Local vision model (qwen2.5-vl-3b) on device | When 4GB+ RAM available |
| Hosted vision via OpenRouter | When credentials configured |
| PDF → image rendering pipeline | `pdf2image` + poppler installed |
| Visual regression in CI | Playwright + pixelmatch integration |
| Diagram → code (Mermaid, PlantUML) | Prompt library + validation |

---

**Status:** `BLOCKED` — awaiting vision model. This skill is ready to activate automatically when `sigma models list --vision` returns available models.