# Derivation

`unlock-plus` is an original DEVCORE skill that extends the upstream
[`unlock`](../unlock/SKILL.md) skill.

- **Upstream skill:** `unlock` by Prompt Advisers / Mark Kashef,
  https://github.com/promptadvisers/unlock, commit
  `80da901353651f37031cada60ecd5a6acf31237a`, AGPL-3.0-or-later.
- **Engine:** [Heretic](https://github.com/p-e-w/heretic) by Philipp Emanuel
  Weidmann, AGPL-3.0-or-later. Heretic performs the model edit; neither `unlock`
  nor `unlock-plus` copies its code.
- **What is new here:** `scripts/discover_local_models.py`,
  `scripts/check_model.py`, `scripts/experiment_record.py`, their tests, and the
  record-format reference. No upstream file is copied into this skill; the
  upstream skill is installed separately and remains byte-identical.
- **Licence:** because this skill is designed to be used with AGPL-3.0
  `unlock`/Heretic and follows their workflow, it is released under
  AGPL-3.0-or-later as well. The full licence text is in `LICENSE`.
- **Tested here:** the scripts and tests in this folder run offline with the
  Python standard library. The actual Heretic edit is *not* tested in this
  environment (no `uv`, no GPU, insufficient disk); see `TEST_REPORT.md` at the
  DEVCORE root.
