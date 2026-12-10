---
name: sigma-document-production
description: Create professional documents, presentations, reports, archives - Markdown, PDF, HTML, DOCX, PPTX, LaTeX, with version control, templates, and automated generation.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Document Production

Use for creating any deliverable document: technical specs, research reports, presentations, user guides, API documentation, project archives, release notes. Emphasis on version control, templates, and automated generation from structured data.

## When to use this skill

- "Write the technical specification for this feature"
- "Create a slide deck for the stakeholder review"
- "Generate API docs from OpenAPI spec"
- "Compile the release notes from git history"
- "Produce a PDF report from the analysis notebook"
- "Archive the project with checksums"

Do not use it for quick notes or temporary scratchpads.

## Prerequisites

- SIGMA runtime
- Pandoc (universal document converter)
- Optional: LaTeX (for PDF via XeLaTeX), Typst, Marp (slides), Quarto
- Templates directory (`.sigma/templates/`)

## Workflow

### 1. Choose the Format

| Output | Best For | Tool Chain |
|--------|----------|------------|
| **Markdown** | Source of truth, version control, diffable | Native |
| **PDF** | Formal delivery, print, archival | Pandoc → XeLaTeX / Typst |
| **HTML** | Web viewing, interactive, searchable | Pandoc / Quarto |
| **DOCX** | Collaborative editing (Word/Google Docs) | Pandoc |
| **PPTX / PDF slides** | Presentations | Marp / Pandoc beamer / Quarto |
| **LaTeX** | Complex math, journal submission | Native / Pandoc |
| **EPUB** | E-readers, offline docs | Pandoc |
| **Archive (ZIP)** | Deliverable package with evidence | `zip` + manifest |

**Rule:** Author in Markdown. Convert to target formats. Never edit generated files.

### 2. Document Structure (Standard Template)

```markdown
---
title: "<Document Title>"
version: "1.0.0"
date: "2026-12-10"
authors: ["<name>"]
status: "draft|review|approved|archived"
classification: "public|internal|confidential"
tags: ["<tag1>", "<tag2>"]
---

# <Title>

## Executive Summary
<2-3 paragraphs for decision makers>

## Table of Contents
<!-- Auto-generated -->

## 1. Introduction
### 1.1 Purpose
### 1.2 Scope
### 1.3 Definitions

## 2. <Main Sections>
...

## Appendices
### A. Glossary
### B. References
### C. Change Log

---
*Generated: <ISO8601> | SHA256: <hash> | Version: <version>*
```

### 3. Authoring in Markdown

**Extensions enabled (Pandoc):**
- `+footnotes` `+tables` `+fenced_code_blocks` `+fenced_code_attributes`
- `+header_attributes` `+link_attributes` `+implicit_figures`
- `+table_captions` `+yaml_metadata_block` `+citations`

**Cross-references:**
```markdown
See [Section 2.1](#section-2.1) or [Figure 3](#fig:architecture).
![Architecture](arch.png){#fig:architecture width="80%"}
```

**Citations (BibTeX/CSL):**
```markdown
As shown by [@smith2024] and [@jones2023].
```
```bash
pandoc doc.md --citeproc --bibliography=refs.bib -o doc.pdf
```

**Mermaid diagrams (rendered in HTML/PDF via Mermaid filter):**
```mermaid
graph TD
    A[Research] --> B[Architecture]
    B --> C[Implementation]
```

### 4. Automated Generation

**From code (API docs):**
```bash
# OpenAPI → Markdown
npx @redocly/openapi-cli bundle openapi.yaml -o openapi-bundled.yaml
pandoc openapi-bundled.yaml -o api-docs.md --from=openapi
```

**From git (release notes):**
```bash
# Conventional commits → changelog
git log --pretty=format:"- %s (%h)" v1.0.0..HEAD --grep="^(feat|fix|perf|refactor)" > CHANGELOG.md
```

**From analysis (report):**
```bash
# Jupyter → PDF report
jupyter nbconvert analysis.ipynb --to pdf --TemplateExporter.exclude_input=True
# Or Quarto (better)
quarto render analysis.ipynb --to pdf
```

**From SIGMA memory (evidence report):**
```bash
python3 -c "
import json, sqlite3
from sigma.memory import MemoryStore
store = MemoryStore('~/.sigma/data/memory.sqlite3')
memories = store.list(layer='knowledge', limit=1000)
# Generate markdown report
"
```

### 5. Presentation Slides (Marp)

```markdown
---
marp: true
theme: default
paginate: true
header: "Project Alpha"
footer: "Confidential | v1.0"
---

# Project Alpha: Q4 Review

---

## Key Metrics

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| D1 Retention | 40% | 42% | ✅ |
| Revenue/Day | $500 | $520 | ✅ |

---

## Next Steps

- [ ] Ship v1.1
- [ ] A/B test onboarding
```

```bash
# Marp CLI (if available) or Pandoc
marp slides.md --pdf --allow-local-files
# Or
pandoc slides.md -t beamer -o slides.pdf -V theme:metropolis
```

### 6. PDF Production (High Quality)

```bash
# Via Pandoc + XeLaTeX (best for fonts, Unicode)
pandoc doc.md \
  --pdf-engine=xelatex \
  -V geometry:margin=1in \
  -V fontsize=11pt \
  -V fontfamily:DejaVu Serif \
  -V monofont:DejaVu Sans Mono \
  --toc --toc-depth=3 \
  --number-sections \
  -o doc.pdf

# Via Typst (faster, modern)
pandoc doc.md -o doc.typ --to=typst
typst compile doc.typ doc.pdf
```

### 7. Version Control & Review

- **Source:** Markdown in git (diffable, mergeable)
- **Review:** PR with rendered PDF/HTML as artifact
- **Approval:** Required reviewers + status check
- **Release:** Tag + generated artifacts attached

### 8. Archive Package (Deliverable)

```
project-alpha-v1.0.0/
├── README.md
├── SPEC.md
├── SPEC.pdf
├── ARCHITECTURE.md
├── ARCHITECTURE.pdf
├── API.md
├── API.pdf
├── slides/
│   ├── review.pdf
│   └── review.pptx
├── evidence/
│   ├── test-report.json
│   ├── audit-report.json
│   ├── benchmark-results.json
│   └── security-audit.json
├── CHECKSUMS.sha256
└── MANIFEST.json
```

**Generate:**
```bash
# Create manifest
find . -type f -name "*.md" -o -name "*.pdf" -o -name "*.json" | sort > MANIFEST.txt
# SHA256
sha256sum $(cat MANIFEST.txt) > CHECKSUMS.sha256
# ZIP
zip -r project-alpha-v1.0.0.zip project-alpha-v1.0.0/
```

### 9. Templates

Store in `.sigma/templates/`:
- `spec.md` — Technical specification
- `report.md` — Research/analysis report
- `slides.md` — Marp presentation
- `changelog.md` — Release notes
- `api.md` — API documentation
- `archive-manifest.json` — Package manifest schema

**Use:**
```bash
cp .sigma/templates/spec.md docs/spec-new-feature.md
# Edit, then render
pandoc docs/spec-new-feature.md -o docs/spec-new-feature.pdf
```

## Rules

- **Markdown is source.** Generated formats are artifacts.
- **Templates enforce consistency.** Don't reinvent structure.
- **Version every document.** Semantic versioning for specs.
- **Checksums for archives.** SHA256 in `CHECKSUMS.sha256`.
- **Accessibility in PDF.** Tagged PDF, alt text for images, reading order.

## Verification

- Source Markdown renders to all target formats without errors
- PDF passes PDF/UA (accessibility) check (`pac3` or `veraPDF`)
- Links resolve (internal + external)
- Cross-references work
- Archive contains all declared files with matching checksums
- Evidence saved to memory with `document` tag

## Integration with SIGMA Runtime

The `documentation` role in the orchestrator produces deliverables at the end of every pipeline.

```bash
sigma plan "Produce the complete deliverable package for the authentication module" --executor model
sigma run "Produce the complete deliverable package for the authentication module" --executor model
```