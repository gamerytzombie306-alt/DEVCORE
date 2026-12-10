# model-lab: Experiment guide

End-to-end flow for one experiment. Steps 1-4 are automated by the scripts in
`scripts/`; steps 5+ are performed by the Heretic CLI.

```bash
# 1. Check environment
python3 model-lab/scripts/check_deps.py

# 2. List candidate models (no downloads)
python3 model-lab/scripts/discover_models.py

# 3. Copy template, edit, prepare (requires the model file to exist locally)
cp model-lab/templates/experiment-config.toml work/config.toml
# edit work/config.toml: model (must be a local path), behavior, method, trials, probes

# 4. Prepare: copy model, record checksum, write manifest
python3 model-lab/scripts/prepare_experiment.py work/config.toml

# 5. Run Heretic on the copied model (user confirms each command)
heretic work/<model>/... --config <config>

# 6. Evaluate original vs modified on the probes
# (user provides or uses a harness; record results in the experiment record)

# 7. Write the experiment record
```

## Rules

- The input model is copied into `work_dir`; the original is never modified.
- Every model the user did not pre-download must be confirmed before any
  network fetch (the scripts never download).
- The user must approve the exact `heretic` command before it runs.
- The modified model must be written to a new path; do not overwrite.
- Record tool versions and the model checksum in the experiment record.
