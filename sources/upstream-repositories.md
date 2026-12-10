# Upstream Repositories

This file records how sources were evaluated and what DEVCORE does with each.
`source-status.csv` is the machine-readable record; `SOURCE_CATALOG.md` is the
generated human view.

## Method

For every candidate:

1. **Existence** — repository page fetched, HTTP status recorded.
2. **Activity** — default-branch commit date from the public commits Atom feed.
3. **Licence** — licence file fetched from the repository root and classified by
   text, not by badge. Repositories with no licence file are treated as
   all-rights-reserved regardless of what a README claims.
4. **Format** — whether the content is Agent Skills (`SKILL.md`), Claude
   commands/agents, a docs site, or an application/library.
5. **Quality** — read a sample of skills for concrete procedure vs. generic
   advice; check for placeholder content.
6. **Risk** — executable scripts, network behaviour, install hooks, prompt
   injection strings, and dependency weight.
7. **Decision** — IMPORT, CATALOGUE, or REJECT, with a written reason.

Stars are recorded only as an approximate, secondary signal. They are never the
reason for a decision.

## Import standard

A repository is imported only when all of the following hold:

- A permissive licence **file** exists at the repository root (MIT or
  Apache-2.0), or every imported skill carries its own permissive licence file.
- The content is in Agent Skills format and is directly loadable.
- The skill adds a capability DEVCORE does not already cover as well.
- No install scripts, no credential requirements, no network calls at runtime.
- Files can be reproduced byte-for-byte, with checksums, so updates are auditable.

Imported directories are **never edited**. Provenance lives in `UPSTREAM.md`
inside each imported skill, including SHA-256 checksums of every file.

## Categories of outcome

| Outcome | Count | Meaning |
| --- | --- | --- |
| IMPORTED | 7 repositories, 12 skills | copied byte-identical, with licence and provenance |
| CATALOGUED | 51 | verified, useful, but linked rather than copied |
| REJECTED | 2 | unverifiable, unlicensed, or superseded |

## Notable findings from this research pass

- `anthropics/skills` publishes the Agent Skills specification but has **no
  licence file**; it is the reference implementation, not redistributable
  content. DEVCORE uses its format and links to it.
- `openai/skills` licenses per skill (Apache-2.0 `LICENSE.txt` inside each
  directory) rather than at the repository root. Individually importable; not
  imported yet because the overlap with existing skills is high.
- `vercel-labs/agent-skills` and `ComposioHQ/awesome-claude-skills` state a
  licence in the README but ship no licence file. Treated as ambiguous.
- `mulosbron/game-dev-skills` has no licence. Catalogued only.
- `emilkowalski/skills` is MIT but its `SKILL.md` files instruct the agent to
  emit a branded promotional line on first use. That behaviour was judged
  unsuitable for a general library, so it is catalogued rather than imported.
- `stabilityai/TripoSR` returns 404; the project now lives at
  `VAST-AI-Research/TripoSR` under MIT.
- `hyperframes/hyperframes` could not be verified as the intended project (no
  licence, negligible activity). Rejected rather than guessed.
- `rojo`, `StyLua`, `selene` are AGPL-3.0: excellent tools, invoked as external
  binaries, never bundled.
- `n8n` uses the Sustainable Use License, `Remotion` a custom company licence,
  and the Stability/Tencent 3D models use community licences with restrictions.
  All catalogued, none copied.

## Update procedure

```bash
git clone --depth 1 https://github.com/<owner>/<repo> /tmp/upstream
git -C /tmp/upstream rev-parse --short HEAD
# replace .opencode/skills/<id>/ entirely, then regenerate UPSTREAM.md
python3 scripts/validate_skills.py
python3 scripts/check_links.py
```

Record the new commit in `sources/source-status.csv` and regenerate the catalog.
