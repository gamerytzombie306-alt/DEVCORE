# LICENSE_AUDIT

Licence summary for DEVCORE V2. Generated from `UPSTREAM.md` files by
`scripts/build_provenance.py`.

## Repository licence

Original DEVCORE content is **MIT** (see `LICENSE`). Imported skills keep
their upstream licence and are not relicensed by inclusion.

## Imported upstreams

| Repository | Skills | Licence | Licence text |
| --- | --- | --- | --- |
| addyosmani/agent-skills | 2 | MIT | `licenses/addyosmani__agent-skills-LICENSE` |
| AgriciDaniel/claude-seo | 1 | MIT | `licenses/AgriciDaniel__claude-seo-LICENSE` |
| aminghaseminia/blender-animation-skill | 5 | MIT | `licenses/aminghaseminia__blender-animation-skill-LICENSE` |
| briiirussell/cybersecurity-skills | 42 | MIT | `licenses/briiirussell__cybersecurity-skills-LICENSE` |
| coreyhaines31/marketingskills | 1 | MIT | `licenses/coreyhaines31__marketingskills-LICENSE` |
| EL4CTEO/blender-skills | 25 | MIT | `licenses/EL4CTEO__blender-skills-LICENSE` |
| gamedev-skills/awesome-gamedev-agent-skills | 2 | Apache-2.0 | `licenses/gamedev-skills__awesome-gamedev-agent-skills-LICENSE` |
| kekurttel/pentest-skills | 7 | MIT | `licenses/kekurttel__pentest-skills-LICENSE` |
| murrtada/bug-bounty-agent-skills | 4 | MIT | `licenses/murrtada__bug-bounty-agent-skills-LICENSE` |
| obra/superpowers | 2 | MIT | `licenses/obra__superpowers-LICENSE` |
| phuryn/pm-skills | 1 | MIT | `licenses/phuryn__pm-skills-LICENSE` |
| promptadvisers/unlock | 1 | AGPL-3.0-or-later (GNU Affero General Public License v3) | `LICENSE (in skill directory)` |
| Rwijngaarden/blender_skills | 3 | MIT | `licenses/Rwijngaarden__blender_skills-LICENSE` |
| VisualxIntelligence/motion-tools-and-skills | 6 | MIT | `licenses/VisualxIntelligence__motion-tools-and-skills-LICENSE` |

## Compliance rules applied

- Nothing was imported without a permissive licence file at the upstream
  root (or a per-skill licence file).
- Unlicensed repositories are catalogued and linked, never copied.
- GPL/AGPL tools are invoked, not bundled (except the pre-existing
  `unlock` skill, which is isolated under its own AGPL licence).
- Copyleft notice: `unlock` (AGPL-3.0-or-later) and `unlock-plus`, which
  builds on it, are copyleft. They live in their own directories, carry
  their own licence, and are NOT covered by the repository's MIT licence.
  Redistributing a combined work that includes them triggers AGPL
  obligations (source availability to network users). Treat them as a
  separate module if you redistribute DEVCORE commercially.
- Apache-2.0 imports keep their licence text; no NOTICE file existed at
  the imported paths.

## Not bundled (catalogued only)

GPL/AGPL/non-OSI/unlicensed projects: Blender (GPL-2.0), Rojo/StyLua/
selene (AGPL-3.0), PyMeshLab (GPL-3.0), ComfyUI (GPL-3.0), FFmpeg
(LGPL-2.1+), n8n (Sustainable Use), Remotion (company licence), Stability
and Tencent 3D models (community licences), hardw00t/ai-security-arsenal
(no licence). See `SOURCE_CATALOG.md`.
