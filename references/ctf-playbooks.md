# CTF Playbooks

## Triage board
| Challenge | Category | Solves | Owner | Status | Notes |
| --- | --- | --- | --- | --- | --- |

Priority = expected points / expected minutes.

## Web
```
source, robots.txt, sitemap, headers, cookies, JWT decode
?id=1' / ?id=1 / ?file=../../etc/passwd
/admin /api /debug /backup; JS bundle endpoints
```
Then: SQLi, SSTI, LFI, SSRF, deserialisation, race, auth bypass.

## Crypto
```
RSA: small e, shared n, common factor, Wiener, related messages
Classical: frequency analysis, known plaintext
XOR: crib drag, key reuse
```
Tools: python, pycryptodome, z3, CyberChef.

## Forensics
```
file, exiftool, binwalk -e, strings
pcap: protocol hierarchy, follow stream, export objects
memory: volatility pslist, filescan, cmdline, netscan
disk: mmls, fls, tsk_recover, timeline
```

## Reverse
```
file, checksec, strings -> main -> compare
gdb: break strcmp, inspect args
ltrace/strace for hints
decompiler: Ghidra/rizin
```

## Pwn
```
checksec, run, cyclic 200 -> crash offset
primitive: overflow / fmt / UAF / heap
local exploit with provided libc -> remote
```

## Misc
```
metadata, hidden files, stego (zsteg, steghide), QR, esolang
read the hint literally
```

## OSINT
```
only public info about the fictional/public target
reverse image, archive.org, username pivots, maps, dates
```

## 20-minute park rule
Stuck? Write 2 lines of notes, post them, switch. Return later with fresh eyes.

## Writeup
```
Challenge / category / points
Recon
Dead ends
Solution (reproducible)
Flag (redact if active)
Lesson
```
