# REJECTED_CANDIDATES

Candidates reviewed and **not** imported, with the reason. A rejection is a
decision, not a judgement of quality: many are excellent projects that simply
cannot be redistributed or are not in Agent Skills format.

Machine-readable history: `sources/source-status.csv`.
Earlier register: `sources/rejected-candidates.md`.

## V2 candidates

| Candidate | Licence | Reason |
| --- | --- | --- |
| [hardw00t/ai-security-arsenal](https://github.com/hardw00t/ai-security-arsenal) | none | No licence file: all rights reserved. Setup scripts download and run external tools. Catalogued only. |
| [clonn/awesome-agent-video-skills](https://github.com/clonn/awesome-agent-video-skills) | MIT | Contains experiments and scripts but **zero `SKILL.md`** files. Would need conversion into skills, not an import. |
| murrtada `bb-report` | MIT | `SKILL.md` has no YAML frontmatter: not loadable in Agent Skills format. |
| murrtada `bb-verify` | MIT | Same: no frontmatter. |
| murrtada `bb-handoff` | MIT | Same: no frontmatter. |
| [stabilityai/TripoSR](https://github.com/stabilityai/TripoSR) | moved | Returns 404. Project now at `VAST-AI-Research/TripoSR` (MIT), catalogued. |
| [hyperframes/hyperframes](https://github.com/hyperframes/hyperframes) | none | No licence, negligible activity, project identity unverifiable. Rejected rather than guessed. |

## V1 candidates (preserved)

| Candidate | Licence | Reason |
| --- | --- | --- |
| [anthropics/skills](https://github.com/anthropics/skills) | none | No licence file. Used as the format reference, not copied. |
| [openai/skills](https://github.com/openai/skills) | Apache-2.0 per skill | Importable per skill, but high overlap; deferred pending a gap analysis. |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | MIT claimed in README | No licence file: ambiguous redistribution rights. |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | Apache-2.0 claimed in README | No licence file; content largely mirrored third-party material. |
| [mulosbron/game-dev-skills](https://github.com/mulosbron/game-dev-skills) | none | No licence. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `SKILL.md` files inject branded promotional text on first use. |
| [ibelick/ui-skills](https://github.com/ibelick/ui-skills) | MIT | Documentation site, not `SKILL.md` skills. |

## Out of scope by policy

These are not "candidates" in the technical sense; they are recorded so the
boundary is explicit and auditable:

- Sexual or intimate synthetic media, including hentai/porn generation and
  sexual deepfakes of any person: refused. See `consented-likeness-workflow`.
- Non-consensual likeness or voice cloning: refused.
- Attack tooling aimed at systems without authorization: refused at execution;
  offensive skills in this library are gated by `authorized-engagement-operator`.
- Malware, credential stealers and hidden telemetry: never imported.

## Reconsidering a rejection

Re-open a rejection only when the blocking fact changes: a licence is added, the
format is converted, or the project is verified. Record the new evidence in the
CHANGELOG rather than silently importing.
