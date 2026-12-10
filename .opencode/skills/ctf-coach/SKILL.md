---
name: ctf-coach
description: Compete in and learn from CTF challenges - category triage, methodology per category, teamwork, writeups and time management. Use when practising for or playing a CTF, or when stuck on a challenge.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [CTF_LAB]
---

# CTF Coach

A CTF is a **time-boxed search problem**. Method beats knowledge: read, classify,
try the cheap thing, record, move on, return.

## When to use this skill

- Playing a jeopardy or attack-defense CTF.
- Stuck on a challenge and need a systematic next step.
- Writing a writeup or teaching the challenge afterwards.
- Preparing a practice plan.

Not for: attacking a real system without scope - that is `authorized-engagement-operator`.

## Required inputs

1. Challenge files, description, category, points, solves.
2. Rules (allowed tools, flag format, team size, internet allowed?).
3. Time remaining.
4. Team roles and current attempts.

## Workflow

### 1. Triage the board

Rank by: solves (many = easier), points, category strength, and "aha distance".
Start with 2-3 warm-up challenges, not the hardest.

```
priority = expected_points / expected_minutes
```

Record a board table: challenge, category, solves, attempts, status, owner.

### 2. Read carefully

- Exact flag format (`flag{...}`, `picoCTF{...}`).
- Hints in the description, file names, metadata.
- Files: `file`, `strings`, hashes, archives (check for hidden files:
  `binwalk`, `7z l`, `exiftool`).

Most easy challenges are solved in this step.

### 3. Category playbooks

**Web**
```
view source, robots.txt, headers, cookies, JWT decode
try ?id=1' / ?id=1 / ?file=../../etc/passwd
check /admin, /api, JS bundle for endpoints and secrets
```
Tools: curl, browser devtools, Burp/ZAP, ffuf, sqlmap (after manual sign).

**Crypto**
```
identify: RSA small e/n, reused nonce, XOR with known plaintext, Vigenere
check for known weak constructions before attacking
```
Tools: python (pycryptodome, z3), sage if available, CyberChef.

**Forensics**
```
file, exiftool, binwalk, strings
pcap: protocol hierarchy, follow stream, export objects
memory: volatility, process list, filescan, cmdline
disk: autopsy/sleuthkit, timeline, deleted files
```

**Reverse**
```
file, checksec, strings -> xrefs, main -> compare
dynamic: gdb + breakpoint at strcmp, ltrace/strace
see reverse-engineering-analyst
```

**Pwn**
```
checksec, run once, cyclic crash -> offset
identify primitive: overflow, format string, UAF
build exploit locally with the provided libc, then remote
```

**Misc / OSINT / AI**
```
read the hint literally; check metadata; decode layers
OSINT: only public info about the intended fictional or public target
```

### 4. Debug your process, not just the challenge

When stuck for 20 minutes:
- Restate the goal and what you know.
- What assumption is unverified?
- Try the dumbest thing (typo? wrong file? hidden hint?).
- Ask a teammate to explain what they see.
- Park it, write two lines of notes, switch challenge.

### 5. Team protocol

- Claim a challenge in the board so nobody duplicates.
- Share findings in one channel with the exact command and output.
- Rotate roles after a solved challenge.
- 30 minutes before the end: consolidate flags, verify submissions.

### 6. Write the writeup

```
Challenge, category, points
Recon (what you observed)
Dead ends (what did not work - most valuable part)
Solution (commands, code)
Flag (redacted if the CTF is active)
Lesson / reusable technique
```

## Expected outputs

- Triage board with priorities.
- Attempt notes per challenge (commands, outputs, hypotheses).
- Solved flags with the method that worked.
- A writeup with dead ends and a lesson.
- Time-management notes for the next CTF.

## Quality checklist

- [ ] Rules read (tools, flag format, team size).
- [ ] Board prioritised by expected value.
- [ ] Notes written while solving, not after.
- [ ] No flag sharing outside the team.
- [ ] Writeup has a reproducible solution.
- [ ] Time box respected per challenge.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Tunnelling on one challenge | missed easy points | 20-minute park rule |
| Not checking metadata | missed hint | exiftool/binwalk early |
| Ignoring solves count | picked a hard challenge | sort by solves |
| No notes | cannot write up | log commands as you go |
| Blind sqlmap | noisy/wrong | manual sign first |

## Verification requirements

- Flag accepted by the platform.
- Writeup reproducible by someone else.
- Confirm challenge files were not modified between attempts.

## References

- `../../../references/ctf-playbooks.md`
- `reverse-engineering-analyst`, `web-pentest`, `digital-forensics-investigator`,
  `authorized-engagement-operator`.
