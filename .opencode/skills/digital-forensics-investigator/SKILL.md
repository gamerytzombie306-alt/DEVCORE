---
name: digital-forensics-investigator
description: Collect, preserve and analyse digital evidence from disks, memory and logs with chain of custody - triage, imaging, timeline, artifact analysis and a defensible report. Use for incident evidence, compromised hosts, or forensic CTF challenges.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [DIGITAL_FORENSICS, CYBERSECURITY_DEFENSIVE]
---

# Digital Forensics Investigator

Forensics is **preservation first, analysis second**. A wrong command can destroy the
only evidence. Work on copies, hash everything, and record what you did.

## When to use this skill

- A host or disk may contain evidence of an incident.
- Analysing a provided image in a CTF or lab.
- Building a timeline after a breach.
- Reviewing logs for what happened and when.

Not for: live containment decisions (`incident-response-commander`), or malware
reverse engineering (`reverse-engineering-analyst`).

## Rules of engagement

- Never analyse the original. Image it, verify the hash, work on the copy.
- Record every action with a timestamp, command and operator.
- Do not execute suspected malware outside a sandbox.
- Handle personal data lawfully; minimise and redact.
- Chain of custody: who had the evidence, when, where, and its hash at each step.

## Required inputs

1. Evidence source (disk, memory dump, logs, phone backup, network capture).
2. Authorization / ownership.
3. Questions to answer (what, when, how, who).
4. Available tools (dd/dcfldd, ewf tools, sleuthkit, volatility, yara, strings).
5. Storage space for images (2x the source size is safe).

## Workflow

### 1. Triage before imaging

```bash
lsblk -o NAME,SIZE,MODEL,SERIAL,RO          # identify the device, read-only if possible
sudo blockdev --setro /dev/sdX             # prefer hardware write blocker
sudo fdisk -l /dev/sdX                     # partition layout
```

Record: device serial, size, partition table, system time, and who was present.

### 2. Acquire and verify

```bash
sudo dcfldd if=/dev/sdX of=/evidence/disk.dd bs=4M hash=sha256 hashlog=/evidence/disk.sha256
# or forensic format with compression + metadata:
sudo ewfacquire /dev/sdX -t /evidence/disk -f encase6 -c best
```

Verify: re-hash the image and compare to the source hash. Two independent hashes
(SHA-256 and MD5) is standard practice.

### 3. Preserve metadata

```bash
date -u > /evidence/notes/time.txt
sudo vol -f memory.raw windows.info 2>/dev/null || true   # memory example
sha256sum /evidence/* >> /evidence/notes/hashes.txt
```

Write a case note: case id, examiner, date, source, hash, storage location.

### 4. Analyse the filesystem

```bash
# work on the image, read-only
mmls disk.dd                      # partitions
fls -o <offset> -r disk.dd > filelist.txt
# extract deleted and live files
tsk_recover -o <offset> disk.dd /evidence/extracted
# timeline
fls -o <offset> -m "/" -r disk.dd | mactime -d -b disk.body > timeline.csv
```

Prioritise: startup persistence, recently modified executables, browser/profile
data, logs, USB history, shell history, deleted files.

### 5. Memory analysis

```bash
vol -f memory.raw windows.pslist
vol -f memory.raw windows.cmdline
vol -f memory.raw windows.netscan
vol -f memory.raw windows.malfind
vol -f memory.raw windows.hashdump      # handle credentials carefully
```

Record the profile/version; volatility 2 vs 3 commands differ.

### 6. Artifact analysis

| Artifact | Location | Question |
| --- | --- | --- |
| Persistence | Run keys, services, cron, launchd, systemd, scheduled tasks | What runs at boot? |
| Executions | Prefetch, Amcache, ShimCache, bash history | What ran? |
| User activity | Browser history, downloads, recent files | Who did what? |
| Network | netstat, firewall logs, pcap | Where did it talk? |
| Credentials | LSA, browser stores, ssh keys | What was exposed? |
| Deletion | $MFT, recycle bin, journal | What was hidden? |

### 7. Build the timeline and the narrative

Merge filesystem MAC times, execution artifacts, logs and network events into one
UTC timeline. Every claim in the report maps to a row and an artifact hash.

### 8. Report

```
Case id / examiner / date
Evidence inventory (source, hash, storage)
Method (commands, tools, versions)
Findings (each with artifact, timestamp UTC, evidence path)
Timeline (top 20 events)
Confidence and gaps
Recommendations
```

## Expected outputs

- Verified image hash and acquisition log.
- Case notes with chain of custody.
- Extracted artifacts and a merged timeline.
- Findings mapped to evidence.
- A report with confidence levels and gaps.

## Quality checklist

- [ ] Original untouched; image hash verified.
- [ ] Every command logged with time.
- [ ] Analysis on a copy, read-only.
- [ ] Timestamps normalised to UTC.
- [ ] Claims traceable to an artifact.
- [ ] Malware not executed on the analysis host.
- [ ] Personal data handled per policy.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Mounting the original read-write | evidence altered | write blocker / loop ro |
| No hash verification | image unusable in court | hash at acquisition |
| Local timezone timeline | wrong ordering | UTC everywhere |
| Running malware | analyst infected | sandbox only |
| Reporting conclusions without artifacts | unsupported | evidence per claim |

## Verification requirements

- Recompute image hash and compare to the acquisition log.
- Cross-check two independent artifacts for each key finding.
- Have a second examiner review the timeline logic.

## References

- `../../../references/forensics-case-template.md`
- Imported: `disk-forensics` (briiirussell/cybersecurity-skills, MIT).
- `incident-response-commander`, `malware-analysis-sandbox`.
