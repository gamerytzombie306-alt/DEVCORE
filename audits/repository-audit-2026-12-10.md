# Repository Audit — 2026-12-10

Scope: the DEVCORE repository as built in this session. Every check below was
executed in the build environment (Android/Termux, Python 3.14.10). Nothing in
this document is a projection.

## Structure

| Metric | Value |
| --- | --- |
| Skills | 40 (28 original, 12 imported) |
| Original skill Markdown | 7,057 lines across 28 files |
| Shared references | 34 documents |
| Templates | 3 |
| Scripts | 8 (6 Python, 2 shell) |
| Source records | 60 repositories |
| Files (excluding `.git`) | 168 |
| Repository size | 1.3M |

## Validation results

```
$ python3 scripts/validate_skills.py
skills: 40 (original: 28, imported: 12)
OK: 40 skills validated, 0 warning(s)
```

Checks performed: YAML frontmatter present and parseable; `name` and `description`
non-empty; description length 40–1024; directory IDs lowercase kebab-case and
unique; required sections present in originals (when to use, workflow, expected
outputs, quality checklist, common failure modes, verification, references); no
placeholder text; `SKILL.md` under 800 lines; code-span paths to shared references
resolve; imported skills have `UPSTREAM.md` with source, commit, licence and date;
SHA-256 checksums of every imported file match.

## Link check

```
$ python3 scripts/check_links.py
local links checked: 92, remote checked: 0, broken: 0, skipped upstream-external: 1
```

The single skipped link is inside the imported `pricing` skill
(`../emails/references/price-change-sequence.md`), a sibling upstream skill not
shipped here. Imported files are not edited; the limitation is recorded in
`sources/import-decisions.md`.

## Secret scan

```
$ python3 scripts/scan_secrets.py
files scanned: 145, findings: 0
```

Patterns: private keys, AWS/GitHub/Slack/Google/OpenAI/Anthropic/Stripe tokens,
JWTs, and generic `secret=`/`password=` assignments with a placeholder allowlist.

## Import integrity

45 files across 12 imported skills were hashed at copy time and re-hashed after
the build (including after an accidental path rewrite that was reverted):

```
checked 45 files, mismatches 0
```

## Source verification

60 repositories were fetched during research:

- 59 returned HTTP 200 at the time of checking; `stabilityai/TripoSR` returned 404
  and was traced to `VAST-AI-Research/TripoSR` (verified 200, MIT).
- Default-branch commit dates came from the public commits Atom feed.
- Licences were classified from fetched licence text, not badges.
- 7 repositories were imported; 51 catalogued; 2 rejected
  (`stabilityai/TripoSR` as moved, `hyperframes/hyperframes` as unverifiable).

## Self-tests

```
$ python3 tests/test_devcore.py
63 passed, 0 failed
```

Includes: `py_compile` for every Python file, all validators, index freshness,
structural assertions, and a negative test proving the validator rejects a
malformed skill and explains why.

## Security review of imported content

| Check | Result |
| --- | --- |
| Install hooks in imported skills | none found |
| Runtime network calls | none described |
| Shell pipelines (`curl \| bash`, `rm -rf /`, `sudo`) | none found |
| Prompt-injection strings (“ignore previous instructions”) | none found |
| Credentials in imported files | none found |
| Executable helpers | Blender `bpy` scripts and a debug helper; not executed by DEVCORE |
| Licence compatibility | MIT / Apache-2.0 only |

## Limitations (explicit)

1. **Not published.** `gh` is unauthenticated in this environment, so no GitHub
   repository exists yet. Publication steps are in `PUBLISH.md`.
2. **No agent CLI available.** Skill discovery was validated structurally
   (paths, frontmatter), not by launching OpenCode or Claude Code.
3. **Remote links not checked.** `check_links.py --remote` was not run; upstream
   URLs were verified individually during research and recorded in
   `sources/source-status.csv`.
4. **Benchmarks are starting points.** Retention, performance and revenue numbers
   in skills are labelled as budgets or scenarios, not measured facts.
