# REJECTED_CANDIDATES

Upstream repositories evaluated for DEVCORE V2 but not imported.
Each entry: repository, reason, check date, and verification method.

## Rules for rejection

A candidate is rejected (not just catalogued) when any of these holds:
- No licence file at repository root and no per-skill licence (all rights reserved → do not copy)
- Licence incompatible with redistribution (e.g. GPL/AGPL for a skill library, non-OSI community licences)
- Executable install hooks, credential stealers, hidden telemetry, or malware-like behaviour
- Unsafe defaults (e.g. disabling TLS, running as root, disabling sandbox)
- Content that violates the non-consensual synthetic-media policy
- Cannot be verified as the claimed project (404, moved, abandoned, unknown identity)
- Overwhelming duplication of an existing DEVCORE skill with no new capability

Rejected candidates remain listed here with reasons; they are never silently dropped.

## Repository rejections

| Repository | Reason | Checked | Verified via |
| --- | --- | --- | --- |
| stabilityai/TripoSR | 404 at original path; project moved to VAST-AI-Research/Trip. | 2026-12-10 | — |
| hyperframes/hyperframes | No licence, low activity, could not verify project identity. | 2026-12-10 | HTTP 200 |

## Products resolved through another legitimate channel

| Product | Outcome | Checked | Verified via |
| --- | --- | --- | --- |
| /unlock skill (Gumroad, free product) | The Gumroad checkout requires authentication, but the same skill is published by the author's org on GitHub. Imported from https://github.com/promptadvisers/unlock at commit `80da901353651f37031cada60ecd5a6acf31237a` (AGPL-3.0-or-later). | 2026-12-10 | Official repo cloned over HTTPS; README matches the video and the promptadvisers.com article. |

The Gumroad bundle also contains a 28-page setup guide and the video prompts that
are not in the GitHub repository. Those extras are not installed; the user can
provide the Gumroad ZIP if they want them added.

Notes:
- Heretic (https://github.com/p-e-w/heretic) was researched but not imported; it is AGPL-3.0-or-later, and the research record is in `sources/heretic-research.json`. The `model-lab` module documents Heretic workflows without importing them.
