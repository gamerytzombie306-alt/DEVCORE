# Recovery and rollback

SIGMA is built to lose at most the work of the task that was running when a
process died - never the completed history.

## State layout

```
$SIGMA_HOME/
  data/
    sigma.sqlite3         model registry, health, quota
    tasks.sqlite3         task graph, events, checkpoints
    memory.sqlite3        layered memory
    skills.sqlite3        installed skill records
    verification.sqlite3  evidence and capability status
    experiments.sqlite3   experiments and config snapshots
  reports/                orchestration and benchmark JSON reports
  audits/                 saved environment audits
  snapshots/              config snapshots (created on demand)
```

## After a crash or restart

```bash
sigma task list --json          # inspect state
sigma run --resume <ROOT_ID>     # continue the orchestration
```

On start, the engine finds tasks left in `running` and:

- retries them if attempts remain (the interrupted attempt counts), or
- marks them `failed` with an "attempts exhausted" error.

Completed tasks are never re-executed. Dependants of a failed task become
`blocked`, not silently skipped.

## Pause, resume, cancel

The task engine exposes `pause()`, `resume()` and `cancel()`. In a CLI run,
interrupt with `Ctrl+C` (the run stops; state is committed) and resume later
with `--resume`. `cancel` marks queued tasks `cancelled`; `pause` keeps them
queued.

## Backups

There is no server to stop, but copy SQLite files **consistently**, not with a
plain `cp` while a process is writing. Use SQLite's backup API:

```bash
python3 - <<'EOF'
import sqlite3, pathlib, os
src_dir = pathlib.Path(os.environ.get("SIGMA_HOME", pathlib.Path.home()/".sigma")) / "data"
dst = pathlib.Path("sigma-backup")
dst.mkdir(exist_ok=True)
for db in sorted(src_dir.glob("*.sqlite3")):
    with sqlite3.connect(db) as source, sqlite3.connect(dst / db.name) as target:
        source.backup(target)
    print("backed up", db.name)
EOF
```

Also export memory (`sigma memory export --out memory.json`) and keep
`reports/` - they are plain JSON.

Restore by stopping SIGMA, replacing the files, and running
`sigma task list` to confirm.

## Configuration rollback

Before a risky config change:

```bash
sigma selfeval snapshot --files sigma.toml --dir snapshots
```

Rollback is intentionally explicit (it overwrites files):

```bash
sigma selfeval rollback <SNAPSHOT_ID> --confirm
```

Changed files are first copied aside as `*.pre-rollback`.

## Database integrity

```bash
python3 - <<'EOF'
import sqlite3, os, pathlib
home = pathlib.Path(os.environ.get("SIGMA_HOME", pathlib.Path.home()/".sigma"))
for db in sorted((home/"data").glob("*.sqlite3")):
    con = sqlite3.connect(db)
    print(db.name, con.execute("PRAGMA integrity_check").fetchone()[0])
    con.close()
EOF
```

If a file is corrupt and no backup exists, delete only that file. The others
are independent; you lose that component's history, not everything.

## Schema upgrades

Each component tracks its own schema version in `schema_migrations`. Opening a
database written by a **newer** build fails loudly instead of risking data - use
the newer build or restore an older backup. Downgrades are not supported.

## Disaster checklist

1. Stop running SIGMA processes.
2. Back up the current (possibly broken) state.
3. Run `PRAGMA integrity_check` on each database.
4. Restore the newest good backup.
5. `sigma task list`, `sigma memory list`, `sigma verify report`.
6. Resume the last orchestration with `sigma run --resume <ROOT_ID>`.
7. Record what was lost in the project memory (`failure` layer) so it is not
   silently forgotten.
