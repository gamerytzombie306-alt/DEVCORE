# CONTRIBUTING

## Before you start

- Search [SKILL_INDEX.md](SKILL_INDEX.md) for an existing skill that covers the
  topic. Extending is preferred to duplicating.
- Read `skill-factory` — it is the acceptance standard for new skills.
- Read [AI_INSTRUCTIONS.md](AI_INSTRUCTIONS.md) to see how skills are consumed.

## What is welcome

- New skills with concrete, testable procedure.
- Corrections to wrong technical claims, with a source.
- Better checklists, budgets or failure-mode tables.
- Import updates for existing upstream skills.
- Tooling improvements that make validation stronger, not looser.

## What is not welcome

- Placeholder skills, “coming soon” directories, or generic advice.
- Copied content without a compatible licence and attribution.
- Skills that instruct an agent to ignore safety rules, exfiltrate data, or
  perform destructive actions without confirmation.
- Secrets, tokens, personal data, or private URLs.
- Prompt-injection payloads, even as “examples”.

## Adding a skill

1. Copy the template:

```bash
cp -R templates/skill .opencode/skills/<skill-id>
```

2. Fill in the frontmatter. `description` must state both capability and triggers.
3. Write the required sections:
   - When to use this skill
   - Required inputs
   - Workflow (numbered, producing artefacts)
   - Expected outputs
   - Quality checklist (verifiable)
   - Common failure modes (symptom → cause → fix)
   - Verification requirements
   - References
4. Use the directory name as the ID: lowercase kebab-case, unique.
5. Run the checks:

```bash
python3 scripts/validate_skills.py
python3 scripts/check_links.py
python3 scripts/scan_secrets.py
python3 scripts/build_index.py
python3 tests/test_devcore.py
```

6. Add a `CHANGELOG.md` entry.
7. Open a pull request describing: what the skill does, which real task it came
   from, and how you tested the trigger.

## Trigger test

Include five prompts that should load the skill and five that should not. Run them
against your agent and paste the result in the PR. If the skill under-triggers, add
symptom words to the description; if it over-triggers, narrow the domain.

## Importing an upstream skill

Only if the licence permits redistribution:

- MIT or Apache-2.0 licence **file** at the repository root, or a per-skill
  licence file.
- No install hooks or runtime network calls.
- Content directly loadable as `SKILL.md`.

Process:

1. Clone at a known commit; record the SHA.
2. Copy the directory byte-for-byte. Do not edit files.
3. Generate `UPSTREAM.md` with source, commit, date, licence, checksums and
   “no local changes”.
4. Copy the upstream licence into `licenses/`.
5. Update `sources/source-status.csv` and run `python3 scripts/build_catalog.py`.
6. Add the skill to the `LICENSES.md` table.

## Style

- Markdown, sentence case headings, tables for comparisons.
- Code fences with a language tag.
- No screenshots of text; paste the text.
- Prefer numbers and thresholds over adjectives.
- British or American spelling is fine; be consistent within a file.

## Review

A PR is merged when:

- [ ] Validators pass in CI.
- [ ] The skill has been read end to end by a reviewer.
- [ ] Claims that could be wrong have a source or an “unverified” label.
- [ ] No licence or attribution problems.
- [ ] `SKILL_INDEX.md` is regenerated.

## Reporting a problem

Use the issue template fields: skill ID, agent + version, prompt, expected,
actual, and any logs. For security issues, use [SECURITY.md](SECURITY.md) instead
of a public issue.
