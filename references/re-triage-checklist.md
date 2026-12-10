# Reverse Engineering Triage Checklist

## Before
- [ ] Binary hashed (SHA-256).
- [ ] Sandbox/VM, no personal credentials.
- [ ] Goal written: flag, algorithm, vulnerability, protocol.
- [ ] Copy made; original untouched.

## Static
- [ ] `file`, architecture, bits, endianness.
- [ ] `checksec`: PIE, NX, canary, RELRO.
- [ ] `strings` filtered for messages, URLs, formats, keys.
- [ ] Imports/exports grouped by interest (crypto, file, network, exec).
- [ ] Entry point and `main` located.
- [ ] Sections: packed? high entropy? suspicious section names?
- [ ] Embedded archives/base64 blobs identified.

## Dynamic
- [ ] Runs in the sandbox; usage captured.
- [ ] `strace`/`ltrace` for file, network, exec.
- [ ] Breakpoint at the success/failure comparison.
- [ ] Controlled input -> observed transformation.
- [ ] Hypothesis confirmed in registers/memory.

## Documentation
- [ ] Function map with renamed functions.
- [ ] Algorithm pseudocode.
- [ ] Addresses recorded with image base.
- [ ] Reproduction script for the solution.
- [ ] Dead ends noted.

## Exit criteria
- [ ] Goal reached OR time box expired with notes.
- [ ] Solution independently verified.
