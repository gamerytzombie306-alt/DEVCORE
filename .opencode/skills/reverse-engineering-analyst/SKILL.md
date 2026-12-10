---
name: reverse-engineering-analyst
description: Reverse-engineer binaries methodically - static analysis, disassembly, dynamic tracing, unpacking, algorithm recovery and documented findings. Use for crackmes, CTFs, vulnerability research or understanding a suspicious binary.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [CTF_LAB, DIGITAL_FORENSICS]
---

# Reverse Engineering Analyst

Reverse engineering is **hypothesis, then confirmation**. Read, guess, test. Never
believe a decompiler without checking the assembly.

## When to use this skill

- A crackme/CTF binary needs a key or flag.
- A malware sample's algorithm must be understood.
- A proprietary format or protocol needs documentation.
- A crash in a binary needs root cause at instruction level.

Not for: merely running a suspicious sample safely (`malware-analysis-sandbox`).

## Scope and ethics

- Only analyse binaries you may analyse: your own, CTF/lab, open source, or
  samples provided for research.
- Do not use recovered keys against third-party software or services.
- Malware stays in the isolated lab.

## Required inputs

1. Binary and SHA-256.
2. Platform/architecture (x86-64, ARM64, .NET, JVM, WASM, Python bytecode).
3. Goal (flag, algorithm, vulnerability, protocol).
4. Sandboxed environment and tooling.
5. Time budget; note when you stop.

## Toolchain

| Layer | Tools |
| --- | --- |
| Triage | `file`, `strings`, `readelf`/`objdump`/`otool`, `rabin2`, `capa`, `Detect It Easy` |
| Disassembly | Ghidra, IDA, Binary Ninja, `objdump -d`, `rizin`, `radare2` |
| Dynamic | gdb/lldb + pwndbg/gef, `strace`/`ltrace`, Frida, x64dbg, WinDbg |
| .NET/Java | dnSpy/ilspycmd, jadx, jd-gui |
| Math | `python` + z3 for constraint solving |
| Emulation | qemu, unicorn |

## Workflow

### 1. Triage

```bash
file bin; sha256sum bin
strings -n 5 bin | grep -iE "flag|password|correct|wrong|usage|http|\.dll"
readelf -h bin; readelf -s bin | head
```

Record architecture, PIE/NX/canary/RELRO (`checksec`), interesting imports,
embedded strings.

### 2. Run it in the sandbox

```bash
./bin                     # usage?
./bin test                # observe output
strace -f -e trace=openat,read,write,execve ./bin test 2>&1 | tail -40
```

The messages ("wrong password", "flag{") tell you where to look.

### 3. Locate the decision

- Search strings for the success/failure message, then xrefs.
- Find `main` (`entry` -> `__libc_start_main` argument) or the exported entry.
- Look for comparisons (`strcmp`, `memcmp`, `cmp`, `test`, `jne`), crypto constants
  (AES S-box, CRC tables), and the input-reading call.

Ghidra: `Search > For Strings`, then `References`. Rename as you learn.

### 4. Form a hypothesis

Example: "`check()` XORs each input byte with key[i] and compares to constant C."

Confirm by:
- Reading the disassembly, not only the decompiler.
- Setting a breakpoint at the comparison and inspecting registers/memory.
- Feeding a controlled input and observing how the transformed value changes.

### 5. Recover the algorithm

```python
# example reconstruction
expected = bytes.fromhex("...")
key = b"..."
flag = bytes(a ^ b for a, b in zip(expected, key))
print(flag)
```

For complex constraints, model in z3:

```python
from z3 import *
x = [BitVec(f"x{i}", 8) for i in range(n)]
s = Solver()
for i in range(n):
    s.add(x[i] ^ key[i] == expected[i])
s.check(); print(s.model())
```

### 6. Handle common obstacles

| Obstacle | Approach |
| --- | --- |
| Packed/UPX | `upx -d`, dump after unpack in memory |
| Anti-debug | patch the check in a copy, or use a stealth plugin |
| VM/bytecode | identify the dispatch loop, dump the handler table |
| Stripped | rely on imports, strings, signatures (FLIRT/lumina) |
| Obfuscated (control flow) | deobfuscation plugin, or trace dynamically |
| Encrypted strings | breakpoint decryption, dump runtime strings |
| Go/Rust binaries | many functions; start at strings and the os/std calls |

### 7. Verify the finding

- The recovered key/flag works in the sandbox binary.
- Independent method agrees (e.g. z3 vs manual).
- For a vulnerability: a minimal PoC that crashes or takes control, with the
  exact offset from a cyclic pattern.

### 8. Document

```
Binary, hash, arch, protections
Goal
Path: entry -> check -> compare
Algorithm (pseudocode)
Solution / vulnerability
Evidence (screenshots, addresses, commands)
Limitations
```

## Expected outputs

- Triage notes with protections and imports.
- Annotated function map.
- Recovered algorithm in pseudocode + working script.
- Verified solution or PoC.
- Written report.

## Quality checklist

- [ ] Binary hashed and analysed in a sandbox.
- [ ] Decompiler output checked against disassembly.
- [ ] Hypothesis confirmed dynamically, not assumed.
- [ ] Solution independently verified.
- [ ] Offsets/addresses recorded relative to image base.
- [ ] No third-party systems affected.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Trusting decompiler | wrong algorithm | check asm |
| Not recording image base | wrong offsets | note base/rebasing |
| Patching the original | lost evidence | work on a copy |
| Brute forcing a huge space | wasted time | understand constraints first |
| Running unknown binary on host | compromise | sandbox |

## Verification requirements

- Re-run the solution from a clean copy.
- Cross-check with a second method.
- Record exact commands and addresses.

## References

- `../../../references/re-triage-checklist.md`
- `malware-analysis-sandbox`, `digital-forensics-investigator`, `ctf-coach`.
