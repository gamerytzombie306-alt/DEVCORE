# LICENSES

## Repository licence

Original DEVCORE content (skills, references, templates, scripts, documentation)
is licensed under the **MIT License** — see [LICENSE](LICENSE).

## Imported skills

Imported skills remain under their upstream licences. Each skill directory carries
an `UPSTREAM.md` with the source repository, commit, licence and file checksums.
Full licence texts are in `licenses/`.

| Imported skill | Upstream | Licence | Licence text |
| --- | --- | --- | --- |
| `roblox-networking` | gamedev-skills/awesome-gamedev-agent-skills | Apache-2.0 | `licenses/gamedev-skills__awesome-gamedev-agent-skills-LICENSE` |
| `game-feel` | gamedev-skills/awesome-gamedev-agent-skills | Apache-2.0 | same |
| `blender-core` | Rwijngaarden/blender_skills | MIT | `licenses/Rwijngaarden__blender_skills-LICENSE` |
| `blender-game-optimization` | Rwijngaarden/blender_skills | MIT | same |
| `blender-export-pipelines` | Rwijngaarden/blender_skills | MIT | same |
| `systematic-debugging` | obra/superpowers | MIT | `licenses/obra__superpowers-LICENSE` |
| `verification-before-completion` | obra/superpowers | MIT | same |
| `security-and-hardening` | addyosmani/agent-skills | MIT | `licenses/addyosmani__agent-skills-LICENSE` |
| `performance-optimization` | addyosmani/agent-skills | MIT | same |
| `create-prd` | phuryn/pm-skills | MIT | `licenses/phuryn__pm-skills-LICENSE` |
| `pricing` | coreyhaines31/marketingskills | MIT | `licenses/coreyhaines31__marketingskills-LICENSE` |
| `seo-audit` | AgriciDaniel/claude-seo | MIT | `licenses/AgriciDaniel__claude-seo-LICENSE` |

Apache-2.0 requires preserving the licence and any NOTICE file. The upstream
repository's licence text is preserved verbatim; no NOTICE file was present in the
imported paths at the recorded commit.

## Attribution

Upstream authors retain copyright. Attribution appears in:

- `UPSTREAM.md` inside each imported skill directory.
- `SOURCE_CATALOG.md` (generated from `sources/source-status.csv`).
- `sources/import-decisions.md`.

## What is not included

No GPL, AGPL, non-OSI, or unlicensed code is redistributed in this repository.
Those projects are catalogued and linked:

| Project | Licence | Why not bundled |
| --- | --- | --- |
| Blender | GPL-2.0 | application dependency |
| Rojo, StyLua, selene | AGPL-3.0 | CLI tools |
| PyMeshLab | GPL-3.0 | GPL library |
| ComfyUI | GPL-3.0 | application |
| FFmpeg | LGPL-2.1+ (GPL optional) | CLI tool |
| n8n | Sustainable Use License | non-OSI |
| Remotion | custom company licence | threshold-based |
| Stability AI models | Stability Community Licence | use restrictions |
| Tencent Hunyuan 3D | Hunyuan Community Licence | territorial restrictions |
| Anthropic skills repo | no licence file | all rights reserved |
| mulosbron/game-dev-skills | no licence file | all rights reserved |

## Using DEVCORE in your product

- Copying original skills into your repository is permitted under MIT; keep the
  copyright notice.
- Imported skills keep their upstream terms. MIT requires the notice; Apache-2.0
  requires the licence and a statement of changes (there are none).
- Links to upstream projects do not grant any licence to their code.

## Reporting a licence issue

If you believe content here is misattributed or improperly licensed, open an
issue titled `licence: <skill-id>` with the evidence. Content will be removed
pending review rather than defended.
