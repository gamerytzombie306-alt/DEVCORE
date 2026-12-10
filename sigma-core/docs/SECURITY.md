# Security

SIGMA CORE treats models, skills, tool output and web content as untrusted. The
controls below are implemented and tested; the limits are stated explicitly.

## Threat model

| Asset | Threat |
|---|---|
| Workspace files | destructive commands, path traversal, symlink escape |
| Credentials | accidental logging, memory storage, prompt exfiltration |
| The device | privilege escalation, device control (`adb`, `su`), fork bombs |
| Agent behaviour | prompt injection from skills or web pages |
| Supply chain | malicious skill scripts, hidden files, opaque payloads |
| Task history | silent corruption, lost state after a crash |

## Implemented controls

- **Command risk classification** (`sigma/security/policy.py`):
  `rm -rf /`, block-device writes, `mkfs`, fork bombs and shutdown are
  `critical`; force-push, recursive deletion, pipe-to-shell, `sudo`/`adb`/`su`
  and destructive SQL are `high`; unknown commands default to `medium`
  (fail-closed, not "safe").
- **Approval gate**: high/critical actions require an approver. With no
  approver configured the answer is **deny**. Decisions are recorded.
- **Path policy**: reads/writes are confined to the workspace; `..` and
  symlink escapes are resolved before checking; writes to `~/.ssh`, `~/.aws`,
  `/etc` and system paths are refused.
- **Secret scanning and redaction** before logs, memory, evidence and provider
  error messages. Provider API keys are scrubbed from errors even if the server
  echoes them.
- **Memory refuses credentials** outright (`MemoryStore.put` raises).
- **Audit log**: append-only JSONL, mode `0600`, redacted.
- **Skill quarantine**: skills with a critical finding or two+ high findings
  are quarantined; installing one requires `--force` *and* the explicit
  confirmation string `install-quarantined`. Hidden files, symlinks,
  executable payloads, prompt-injection and exfiltration patterns are flagged.
- **No secrets in config**: `api_key_env` must be an environment variable name.
- **Provider timeouts and bounded retries** (retry only 408/429/5xx/network).

## What is NOT protected

- SIGMA is not an OS sandbox. A command the user approves runs with the user's
  permissions. For untrusted code, use a container or VM.
- The path policy is advisory for code that does not use it; it is enforced by
  the components that call it, not by the kernel.
- Prompt injection can still influence a model's *text*. The defense is that
  consequential actions go through the risk/approval gate, not that the model
  is trusted.
- Local model servers (Ollama) have no authentication by default and should
  bind to localhost only.
- Skill auditing is static inspection. It reduces risk; it cannot prove a
  script is harmless.

## Handling credentials

1. Export the key in your shell.
2. Reference it by name in `sigma.toml`:
   ```toml
   api_key_env = "OPENAI_API_KEY"
   ```
3. Never paste keys into a chat, a skill, a benchmark file or memory. SIGMA
   scans and rejects them, but prevention is better than detection.

If a key leaks: revoke it at the provider first, then rotate, then clean logs
and history.

## Reporting a vulnerability

Open a private security advisory on the repository, or contact the maintainer
listed in `SECURITY.md` at the repository root. Do not include live credentials
in a report.
