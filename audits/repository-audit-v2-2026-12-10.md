# Repository Audit - V2 (2026-12-10)

Scope: DEVCORE V2 expansion, built on the V1 audit
(`repository-audit-2026-12-10.md`). All checks below were executed in the build
environment.

## Structure

| Metric | V1 | V2 |
| --- | --- | --- |
| Skills | 40 | **167** |
| Original | 28 | **65** |
| Imported | 12 | **102** |
| Upstream repositories imported from | 7 | **14** |
| Shared references | 34 | **51** |
| Routing modes | - | **13** |
| Sources catalogued | 60 | **69** |
| Files (excluding `.git`) | ~150 | 956 |

## Validation (executed)

```
validate_skills.py    OK: 167 skills validated, 0 warning(s)
check_links.py        local links checked: 838, broken: 0, skipped upstream-external: 8
scan_secrets.py       files scanned: 935, findings: 0
build_modes.py        13 modes, all skill ids valid
build_graph.py        167 skills, 4 requires edges, no cycles
build_provenance.py   14 upstreams, 102 imports
build_index.py        up to date
build_catalog.py      up to date
test_devcore.py       371 passed, 0 failed
```

## Import integrity

- 102 imported skills, each with `UPSTREAM.md`: source URL, path, commit,
  import date, licence, SHA-256 per file.
- The validator re-hashes every imported file on every run. Zero mismatches.
- Imported files were never edited. When a link-path rewrite accidentally
  touched V1 imports earlier, they were restored from upstream and re-verified.

## Security review

Per-upstream review in `sources/security-review.csv`:

- No install hooks in imported directories.
- No runtime network calls described.
- No hidden telemetry, credential access or prompt injection.
- Upstream `install.sh` files (kekurttel, murrtada, EL4CTEO) were **not**
  imported and never executed.
- Deliberately vulnerable example apps are marked "never deploy".
- Offensive skills are gated by `authorized-engagement-operator` (graph edges).

## Licence review

- Redistributed content is MIT or Apache-2.0 only.
- 14 upstream families recorded in `LICENSE_AUDIT.md`; licence texts verbatim in
  `licenses/`.
- `unlock` (AGPL-3.0-or-later) is an isolated copyleft module, not relicensed by
  the repository MIT licence. This is a known compliance constraint for
  redistribution and is documented rather than hidden.
- Unlicensed, GPL/AGPL and non-OSI projects are catalogued and linked, not copied.

## Executed creative test

FFmpeg 9.1 installed; generated a 3 s clip, probed it, encoded 9:16, burned
subtitles, measured loudness and verified decode integrity. Loudness came out at
-21.8 LUFS, below the -14 target, which the QA skill correctly flags. Details in
`TEST_REPORT.md`.

## Blocked

Blender render, wireless capture, malware sandbox, forensics tooling, browser
automation and live agent discovery: tools or hardware not available in this
environment. Each is listed with the reason and how to run it in
`TEST_REPORT.md`.

## Conclusion

Structurally valid, reproducible, secret-free, licence-registered. Capability
claims that require missing tools are marked BLOCKED, not asserted.
