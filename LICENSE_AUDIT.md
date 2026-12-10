# LICENSE_AUDIT

Licence summary for DEVCORE V2.

## Repository licence (original content)

MIT — see `LICENSE`.

## Imported skills

Each imported skill retains its upstream licence. Full licence text is stored in
`licenses/<owner__repo>-LICENSE` and referenced from `UPSTREAM.md` inside the skill.

| Imported skill | Upstream | Licence | Licence text | Commit |
| --- | --- | --- | --- | --- |
| unlock | https://github.com/promptadvisers/unlock | AGPL-3.0-or-later | `licenses/promptadvisers__unlock-LICENSE` (also `LICENSE` inside the skill) | `80da901353651f37031cada60ecd5a6acf31237a` |

`unlock-plus` is an original DEVCORE skill derived from the `unlock` workflow; it is
also released under AGPL-3.0-or-later (full text in `.opencode/skills/unlock-plus/LICENSE`)
with attribution in its `DERIVATION.md`.

## Linked (not imported) sources

Catalogued in `sources/source-status.csv` with licence classification from fetched
licence text. Links do not convey any licence to DEVCORE users.

## What is excluded

- No GPL/AGPL code redistributed **except the explicitly requested `unlock` skill**
  (AGPL-3.0-or-later, by Prompt Advisers / Mark Kashef, included verbatim with its
  licence and attribution). The rest of DEVCORE remains MIT. Distributing DEVCORE
  with `unlock` included means the `unlock` directory is governed by the AGPL;
  keep its `LICENSE` intact.
- No non-OSI community licences redistributed (Stability, Tencent Hunyuan, etc.)
- No unlicensed content copied (no licence file = all rights reserved)
- No synthetic-media licences permitting non-consensual likeness

## Reporting

Licence concerns: open an issue titled `licence: <skill-id>` with evidence.
