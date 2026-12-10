---
name: skill-factory
description: Create, review, version and maintain agent skills in the Agent Skills format — triggers, workflows, checklists, references, validation and upstream provenance. Use when adding a skill to this library, converting a process into a skill, or reviewing a contributed skill.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: meta
  devcore/version: 1.0.0
---

# Skill Factory

A skill is **executable documentation for an agent**. If a competent engineer
cannot follow it and produce the same result, it is not a skill yet.

## When to use this skill

- Adding a new skill to DEVCORE or another library.
- Converting a runbook, checklist or postmortem into a skill.
- Reviewing a contributed or imported skill.
- Fixing a skill that is never triggered, or triggers too often.
- Updating an imported skill from upstream.

## Required inputs

1. The task the skill should perform, with 2–3 real examples.
2. The audience: which agent, which environment, which tools.
3. Existing skills it might overlap.
4. Any source material and its licence.
5. Success criteria for the skill itself.

## The format

```
.opencode/skills/<skill-id>/
├── SKILL.md          # required, with YAML frontmatter
├── references/       # optional, long-form detail
├── scripts/          # optional, deterministic helpers
└── templates/        # optional, output scaffolds
```

Frontmatter:

```yaml
---
name: human-readable-name
description: What it does AND when to use it. Include trigger words.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: <category>
  devcore/version: 1.0.0
---
```

Rules:
- `<skill-id>` = directory name, lowercase kebab-case, unique, 1–64 chars.
- `name` is a display label; the ID comes from the path.
- `description` is the only thing the agent sees before loading. It must contain
  both capability and triggers, and name a few concrete symptoms.
- Keep `SKILL.md` under ~500 lines; move detail to `references/`.
- No secrets, no credentials, no personal data.

## Workflow

### 1. Check for overlap first

Search the library for existing skills. If 70% overlaps, extend the existing skill
and add a section, rather than creating a near-duplicate. Duplicates dilute
discovery and split maintenance.

### 2. Write the description for retrieval

Bad: `Helps with games.`
Good: `Design and balance Roblox/mobile game economies — currency sources, sinks,
inflation, pricing and progression. Use when the economy inflates, players hit a
wall, or prices feel unfair.`

Include: domain, verbs, artefacts, and 2–3 symptoms a user would type.

### 3. Structure the body

Required sections, in order:

1. **When to use / not use** — concrete triggers.
2. **Required inputs** — what must exist before starting.
3. **Workflow** — numbered, ordered, with decision points.
4. **Expected outputs** — artefacts, not vibes.
5. **Quality checklist** — checkboxes a reviewer can verify.
6. **Common failure modes** — table of symptom → cause → fix.
7. **Verification requirements** — how to prove it worked.
8. **References** — internal paths and external sources.

Optional: rules/non-negotiables, budgets, templates, examples.

### 4. Make it executable

- Every step names an artefact or a decision.
- Include concrete numbers, thresholds, or formulas where possible.
- Include one short example (code, table, or template), not five.
- Prefer "run `scripts/x.py`" over "validate the output".
- Avoid hedging ("consider", "maybe"). State the default and the exception.

### 5. Add references, not bloat

Move long tables, schemas and examples to a `references/` subdirectory and link them. The main
file stays scannable.

### 6. Validate

```bash
python3 ../../../scripts/validate_skills.py
python3 ../../../scripts/check_links.py
python3 ../../../scripts/scan_secrets.py
```

The validator checks: frontmatter parses, required fields exist, id matches
directory, description length and trigger words, required sections present, no
duplicate IDs, no unfinished placeholder text.

### 7. Test the trigger

Write 5 prompts that should load the skill and 5 that should not. Give them to an
agent with the skill installed; check the selection. If it under-triggers, add
symptom words to the description. If it over-triggers, narrow the domain.

### 8. Version and changelog

- `devcore/version` follows semver for the skill itself.
- Breaking workflow change → major.
- New section/step → minor.
- Wording fix → patch.
- Record the change in `CHANGELOG.md` with the skill id.

### 9. Import or write?

| Situation | Action |
| --- | --- |
| Upstream is permissive and maintained | import pristine + `UPSTREAM.md` |
| Upstream is restrictive or unlicensed | catalogue + link only |
| Upstream overlaps an original | keep original, cite upstream as reference |
| Upstream is stale but useful | import with a "stale" note and a review date |

Never copy content without a compatible licence. Never edit an imported file in
place; update from upstream or fork with a documented diff.

## Expected outputs

- `SKILL.md` with valid frontmatter and required sections.
- Optional `references/`, `scripts/`, `templates/`.
- Validation output (all checks passing).
- Trigger test results (5 positive, 5 negative prompts).
- Changelog entry and version.

## Quality checklist

- [ ] ID matches directory; lowercase kebab-case; unique.
- [ ] Description states capability + triggers + symptoms.
- [ ] No overlap > 70% with an existing skill.
- [ ] Workflow is ordered and produces artefacts.
- [ ] Checklist items are verifiable.
- [ ] Failure modes table present.
- [ ] Verification is concrete (commands/tests).
- [ ] Validator passes; links resolve.
- [ ] Trigger test done.
- [ ] Licence and provenance recorded.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Vague description | never loaded | add triggers + symptoms |
| Generic advice | no better than a blog | concrete steps/numbers |
| Too long | agent skims | move detail to references |
| Duplicate skill | inconsistent advice | merge |
| No verification | unverifiable claims | commands/evidence |
| Placeholder content | false completeness | remove or finish |
| Licence ignored | legal risk | check before import |

## Verification requirements

- Run the validator and paste the result.
- Resolve every relative link (automated).
- Confirm no secret patterns and no executable instructions that were not reviewed.
- Confirm the trigger test was actually run, with the prompts listed.

## References

- `../../../templates/skill/SKILL.md` — copy this to start.
- `../../../references/agent-skills-format.md` — format and compatibility notes.
- `../../../scripts/validate_skills.py` · `../../../scripts/check_links.py` · `../../../scripts/scan_secrets.py`
- Spec: <https://github.com/anthropics/skills> (`spec/agent-skills-spec.md`),
  catalogued not imported.
