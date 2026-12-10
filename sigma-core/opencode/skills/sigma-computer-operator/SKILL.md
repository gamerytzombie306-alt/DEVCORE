---
name: sigma-computer-operator
description: Filesystem, shell, process and environment operations - read, write, search, execute, inspect with safety guards and audit trail.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Computer Operator

Use for any task that needs to interact with the host system: read/write files, run commands, search code, inspect processes, manage environment. All operations are logged, safety-checked and reversible where possible.

## When to use this skill

- "Create a file with this content"
- "Search for all uses of this function"
- "Run the test suite and show failures"
- "Check disk space and memory"
- "Inspect the git history for this file"
- "Create a backup before modifying"

Do not use it for destructive actions without explicit confirmation.

## Prerequisites

- SIGMA runtime
- Terminal access (the environment this runs in)
- Path policy configured (see `sigma/security/policy.py`)

## Safety Model

Every operation is classified by risk:

| Risk | Examples | Approval |
|------|----------|----------|
| **low** | read, search, list, stat, git log | Automatic |
| **medium** | write (inside workspace), mkdir, git add, pip install | Automatic (configurable) |
| **high** | delete, overwrite, chmod +x, shell pipes, npm install | Requires approval |
| **critical** | rm -rf /, dd, fdisk, sudo, reboot, format | Explicit confirmation + audit log |

**Path policy:** Operations outside the configured workspace are denied by default. Reads outside may be allowed; writes never.

## Workflow

### 1. Inspect Before Modify

```bash
# Always read first
cat path/to/file.py
# Or search
rg "function_name" --type py
```

### 2. Plan the Change

- What files?
- What commands?
- What is the rollback?

### 3. Execute with Evidence

```bash
# Write with atomic replace
python3 -c "
import pathlib
path = pathlib.Path('file.py')
backup = path.with_suffix('.py.bak')
backup.write_text(path.read_text())
path.write_text(new_content)
"
# Verify
cat file.py
# Run tests
pytest -x
```

### 4. Record Outcome

- Success: log what changed, run verification
- Failure: log error, rollback from backup, record in memory (failure layer)

## Core Operations

### Filesystem

| Operation | Command | Risk | Notes |
|-----------|---------|------|-------|
| Read | `cat`, `head`, `tail`, `read` tool | low | Always safe |
| Write (new) | `write` tool, `tee` | medium | Atomic write preferred |
| Write (overwrite) | `edit` tool, `sed -i` | high | Backup first |
| Delete | `rm`, `unlink` | high | Confirmation required |
| List | `ls`, `find`, `glob` tool | low | |
| Search | `rg`, `grep`, `grep` tool | low | |
| Copy | `cp`, `shutil.copy2` | medium | |
| Move | `mv`, `shutil.move` | medium | |

### Shell/Process

| Operation | Command | Risk | Notes |
|-----------|---------|------|-------|
| Run command | `shell` tool, `subprocess.run` | medium/high | Depends on command |
| Background | `shell background=true` | high | Track PID |
| Kill | `kill`, `pkill` | high | Confirmation |
| Inspect | `ps`, `top`, `htop` | low | |

### Git

| Operation | Command | Risk | Notes |
|-----------|---------|------|-------|
| Status/log/diff | `git status`, `log`, `diff` | low | |
| Add/commit | `git add`, `commit` | medium | |
| Push | `git push` | high | Confirmation |
| Reset/checkout | `git reset --hard`, `checkout` | critical | Destroys work |

### Environment

| Operation | Command | Risk | Notes |
|-----------|---------|------|-------|
| Read env | `env`, `printenv`, `os.environ` | low | |
| Set env (session) | `export VAR=val` | low | |
| Set env (persistent) | `.bashrc`, `.profile` | medium | |

## Rules

- **Never run a command you don't understand.** If unsure, ask.
- **Backup before overwrite.** `cp file file.bak` or use atomic write.
- **Redact secrets in logs.** The `sigma/security/secrets.py` redactor runs on all output.
- **Confirm destructive actions.** `rm`, `git reset --hard`, `dd`, `sudo` need explicit approval.
- **Stay in workspace.** Path policy enforces this.
- **Log everything.** Every shell command, file write, and result goes to the audit log.

## Verification

- Every operation has a corresponding audit log entry
- No unapproved high/critical operations executed
- Rollback tested for write/delete operations
- Path policy violations are rejected and logged

## Integration with SIGMA Runtime

The `computer-operator` skill is used by the `developer` and `debugger` roles when they need to interact with the filesystem or run commands.

```bash
# The orchestrator automatically assigns tasks needing file ops to roles with this skill
sigma run "Refactor the router to add a new scoring factor" --executor model
```