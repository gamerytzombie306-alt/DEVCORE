# SECURITY_SKILLS

Security research and engineering skills in DEVCORE V2. Offensive capability is
always paired with an authorization gate.

## Authorization posture

Every offensive workflow is gated by [`authorized-engagement-operator`](.opencode/skills/authorized-engagement-operator/SKILL.md),
which requires a written scope, target ownership evidence, a testing window and
stop conditions before any command runs. The graph records this as a `requires`
edge (`skill-graph.json`).

Permitted targets:

- Systems you own.
- Systems you have written authorization to test.
- Public bug-bounty programs within their published scope.
- CTF and lab environments, including deliberately vulnerable apps.
- Malware samples in an isolated sandbox.

Never: arbitrary networks, third-party systems, or a target whose ownership is
unclear.

## Original security skills (13)

| Skill | Scope |
| --- | --- |
| `authorized-engagement-operator` | Scope, rules of engagement, evidence, stop conditions |
| `wireless-security-lab` | WPA/WPA2/WPA3, WPS, 802.1X on authorized APs |
| `digital-forensics-investigator` | Chain of custody, imaging, timeline, artifacts |
| `malware-analysis-sandbox` | Isolated static/dynamic analysis, IOCs, detections |
| `reverse-engineering-analyst` | Static/dynamic RE, algorithm recovery, PoC |
| `osint-investigator` | Lawful collection, attribution discipline |
| `threat-intel-analyst` | Source grading, IOC enrichment, ATT&CK, exposure |
| `incident-response-commander` | Triage, containment, eradication, recovery, postmortem |
| `ai-app-security-tester` | Prompt injection, tool abuse, exfiltration, agent autonomy |
| `ctf-coach` | Category playbooks, time management, writeups |
| `security-auditor` | Code/app/agent audit, STRIDE, OWASP, authz, secrets |
| `multiplayer-security-auditor` | Roblox/multiplayer exploitability audit |
| `dependency-auditor` | Licences, vulnerabilities, supply chain |

## Imported security families

| Family | Source (MIT unless noted) | Skills |
| --- | --- | --- |
| Defensive, web/API/cloud/forensics/IR | briiirussell/cybersecurity-skills | 42 skills: `threat-modeling`, `owasp-audit`, `api-audit`, `iam-audit`, `cloud-audit`, `container-audit`, `cicd-security`, `secrets-audit`, `prompt-injection`, `agent-supply-chain-audit`, `disk-forensics`, `malware-triage`, `incident-triage`, `siem-detection`, `soc-operations`, `threat-hunting`, `osint-recon`, `recon`, `web-pentest`, `red-team-engagement`, `vuln-research`, `fuzzing-harness`, `variant-analysis`, `native-code-review`, `mobile-audit`, `crypto-audit`, `privacy-engineering`, `personal-opsec`, `security-comms`, `patch-sweep`, `scanner-pipeline`, `log-watch`, `finding-triage`, `breach-patterns`, `business-logic-testing`, `ai-risk-management`, `control-audit`, `csf-mapping`, `hipaa-audit`, `pci-audit`, `security-start`, `dependency-audit` |
| Offensive labs | kekurttel/pentest-skills | `exploitation`, `osint`, `post-exploitation`, `privilege-escalation`, `reporting`, `web-app`, `wireless` |
| Bug bounty | murrtada/bug-bounty-agent-skills | `bb-methodology`, `evidence-hygiene`, `hunt-graphql`, `hunt-llm-ai` |

Provenance and commits: [SOURCE_PROVENANCE.md](SOURCE_PROVENANCE.md). Licences:
[LICENSE_AUDIT.md](LICENSE_AUDIT.md).

## Practical lab environments

| Lab | What it is | Where |
| --- | --- | --- |
| `examples/target` in briiirussell skills | Deliberately vulnerable Node app | `.opencode/skills/*/examples/target` |
| kekurttel benchmarks | Vulnerable services with scoring tasks | upstream repo, not imported |
| OWASP Juice Shop | Classic vulnerable web app | catalogued: `juice-shop/juice-shop` |
| CTF platforms | Boxes and challenges | use `ctf-coach` |
| Your own test place | Roblox/mobile | use `multiplayer-security-auditor` |

The deliberately vulnerable examples are **never** to be deployed on a reachable
network. They exist to be attacked locally.

## Safety rules encoded in the skills

- Written authorization before active testing.
- Passive before active; rate limits; no DoS.
- Test accounts, never real customer data.
- Stop on real PII or production outage.
- Evidence redacted, hashed, retained per policy.
- Malware only in a disposable, network-isolated VM.
- Likeness/voice work only with signed consent.

## Tooling

Common prerequisites (declared per skill, not bundled): `nmap`, `ffuf`, `sqlmap`,
`burp`/`zap`, `aircrack-ng`, `hashcat`, `ghidra`, `gdb`, `volatility3`, `sleuthkit`,
`yara`, `capa`, `semgrep`, `trivy`, `gitleaks`.

Import tooling wisely: many are GPL/AGPL. Invoke them as external binaries; do not
bundle them into DEVCORE.
