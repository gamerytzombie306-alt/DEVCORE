# Import Decisions

Detailed rationale for the twelve imported skills. Every import is byte-identical
to the upstream commit listed; local changes are not permitted, because they
would silently diverge from upstream.

## Summary

| Imported skill | Upstream | Commit | Licence | Why it earns a slot |
| --- | --- | --- | --- | --- |
| `roblox-networking` | gamedev-skills/awesome-gamedev-agent-skills | `38c4a02` | Apache-2.0 | Remote contract and anti-exploit procedure complements the original Roblox skill without duplicating it |
| `game-feel` | gamedev-skills/awesome-gamedev-agent-skills | `38c4a02` | Apache-2.0 | Engine-neutral juice recipes; no original skill covered moment-to-moment feel |
| `blender-core` | Rwijngaarden/blender_skills | `b1b21df` | MIT | Execution model referenced by the two Blender pipeline skills |
| `blender-game-optimization` | Rwijngaarden/blender_skills | `b1b21df` | MIT | Concrete per-platform budgets and scripts; complements `blender-asset-engineer` |
| `blender-export-pipelines` | Rwijngaarden/blender_skills | `b1b21df` | MIT | Verified per-engine export presets, including Roblox |
| `systematic-debugging` | obra/superpowers | `22f0b46` | MIT | Enforces root-cause-first discipline; pairs with the original testing skill |
| `verification-before-completion` | obra/superpowers | `22f0b46` | MIT | Small, high-leverage rule: no completion claim without evidence |
| `security-and-hardening` | addyosmani/agent-skills | `57d90c8` | MIT | Web-focused hardening checklist that extends `security-auditor` |
| `performance-optimization` | addyosmani/agent-skills | `57d90c8` | MIT | General/web performance method; complements `mobile-performance-engineer` |
| `create-prd` | phuryn/pm-skills | `9af7bfd` | MIT | Fills the product-spec gap before launch work |
| `pricing` | coreyhaines31/marketingskills | `e3c5fbb` | MIT | Pricing/packaging method with references; complements revenue strategy |
| `seo-audit` | AgriciDaniel/claude-seo | `b209a09` | MIT | Auditable SEO method for web-facing products |

## Rejected imports (and why)

| Candidate | Reason |
| --- | --- |
| `anthropics/skills` | No licence file. Format is used as a reference, content is not copied. |
| `openai/skills` | Per-skill Apache-2.0 allows import, but overlap with existing skills is high and each skill needs its own notice file. Deferred. |
| `vercel-labs/agent-skills` | MIT claimed in README only; no licence file. Ambiguous. |
| `ComposioHQ/awesome-claude-skills` | README claims Apache-2.0, no licence file; content is largely mirrored third-party material. |
| `mulosbron/game-dev-skills` | No licence. |
| `emilkowalski/skills` | Branded canned response embedded in SKILL.md. |
| `ibelick/ui-skills` | Not in SKILL.md format. |
| `nextlevelbuilder/ui-ux-pro-max-skill` | Useful, but heavy overlap with `game-ui-ux-director`; candidate for a future version. |
| `affaan-m/ECC`, `alirezarezvani/claude-skills`, `wshobson/agents`, `github/awesome-copilot` | Large collections with high duplication and non-skill formats. Catalogued for reference. |

## Known limitation of imported skills

Imported skills keep their upstream text, so a few reference sibling skills that
DEVCORE does not ship (for example `pricing` links to `../emails/references/`).
`scripts/check_links.py` reports these as `skipped upstream-external` instead of
patching them. If you need the sibling, import it too.

## Update process

1. `git clone --depth 1 <upstream>` and note the new commit.
2. Replace the entire skill directory (including `UPSTREAM.md` regeneration).
3. Re-run `python3 scripts/validate_skills.py` — checksums must match.
4. Update the commit in `sources/source-status.csv` and this table.
5. Record the change in `CHANGELOG.md`.
