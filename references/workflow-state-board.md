# Workflow State Board

| Step | Owner | Status | Inputs | Outputs | Started | Finished | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| research | | pending | question | sources/source-status.csv | | | |
| spec | | pending | research | docs/spec.md | | | |
| build | | pending | spec | src/**, tests/** | | | |
| verify | | pending | build | audits/verification.md | | | |
| publish | | pending | verify + human gate | release tag | | | |

## Status values
`pending` -> `running` -> `done` | `failed` | `blocked` | `skipped`

## Rules
- One owner per row.
- A row is `done` only when its outputs exist and pass acceptance.
- `failed` includes the exact error and the attempt count.
- `blocked` names the person or decision needed.
- Never delete rows; mark `skipped` with a reason.

## Resume protocol
1. Read this board.
2. Verify outputs on disk (hash or existence), do not trust status alone.
3. Resume at the first row whose outputs are missing or invalid.
