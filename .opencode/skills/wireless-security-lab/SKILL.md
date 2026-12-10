---
name: wireless-security-lab
description: Assess Wi-Fi security (WPA/WPA2/WPA3, WPS, enterprise 802.1X) on networks you own or are authorised to test - monitor mode, capture, cracking in a lab, rogue-AP awareness, and mitigation. Use for wireless lab testing, home/SMB Wi-Fi audits or CTF wireless challenges.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: security
  devcore/version: 1.0.0
  devcore/modes: [AUTHORIZED_PENTEST, CTF_LAB, CYBERSECURITY_DEFENSIVE]
  devcore/requires: [authorized-engagement-operator]
---

# Wireless Security Lab

Wi-Fi testing is high-risk: radio spills beyond walls, and a deauthentication frame
harms every client on the AP. Only ever test an AP you own or have written
authorization to test, in a lab or with the owner present.

## When to use this skill

- Auditing your own home/SMB Wi-Fi.
- A CTF wireless challenge on provided hardware.
- Authorised wireless assessment with a signed scope.
- Evaluating WPA3 transition mode, WPS exposure, or rogue-AP risk.

Not for: attacking neighbours, cafés, hotels, or any AP without permission.
Not for jamming or disrupting networks in use.

## Hard preconditions

- [ ] Written authorization naming the SSID/BSSID and the allowed techniques.
- [ ] Adapter with monitor mode and packet injection (check chipset support).
- [ ] A lab AP you control, or a maintenance window for the real one.
- [ ] No clients depend on the network during the test.
- [ ] Legal note: passive capture can still be regulated; follow local law.

## Required inputs

1. Target SSID(s), BSSID(s) and band.
2. Authorization document.
3. Adapter model / driver.
4. Whether enterprise (802.1X) is in scope.
5. Lab environment details (AP, clients, test credentials).

## Workflow

### 1. Inventory the radio environment

```bash
ip link                    # find the wireless interface
iw dev                     # confirm it exists
sudo airmon-ng             # processes that may interfere
sudo airmon-ng start wlan0 # monitor interface (name varies)
sudo airodump-ng wlan0mon  # passive survey: BSSIDs, channels, encryption
```

Record channel, encryption (WPA2-PSK / WPA3-SAE / WPA2-Enterprise / OWE),
signal, and clients. Stay passive at this stage.

### 2. Classify the AP

| Beacon shows | Meaning | Attack surface |
| --- | --- | --- |
| WPA2-PSK | pre-shared key | handshake/PMKID offline crack |
| WPA3-SAE | dragonfly | hard offline; downgrade modes matter |
| WPA2/WPA3 mixed | transition mode | WPA2 path still exposed |
| WPA2-Enterprise | 802.1X | rogue AP, credential capture (authorised) |
| WPS enabled | PIN | Pixie Dust / brute force |
| Open / OWE | none / opportunistic | evil twin, captive portal |

### 3. Capture in the lab (WPA2-PSK, authorized)

```bash
# PMKID first - needs no clients to deauth
sudo hcxdumptool -i wlan0mon -o capture.pcapng --enable_status=1
sudo hcxpcapngtool -o hash.hc22000 capture.pcapng

# or handshake (only with owner consent; deauth disrupts clients)
sudo airodump-ng -c <ch> --bssid <bssid> -w hs wlan0mon
sudo aireplay-ng --deauth 3 -a <bssid> wlan0mon
```

Use a small deauth count, never continuous. Better: capture a natural handshake by
reconnecting a test client.

### 4. Crack offline against a known test password

```bash
hashcat -m 22000 hash.hc22000 wordlist.txt
# or
aircrack-ng -w wordlist.txt hs-01.cap
```

Do this only against your own lab password or the engagement's test credentials.
Reportable finding: weak passphrase, WPS enabled, WPA2-only, default key patterns.

### 5. WPS check (lab only)

```bash
sudo wash -i wlan0mon
sudo reaver -i wlan0mon -b <bssid> -vv
```

WPS PIN is a real vulnerability; stop after confirming it, do not brute-force a
production AP for hours.

### 6. Enterprise / rogue AP awareness

- If 802.1X is in scope, test with test credentials and a lab client.
- For defence: deploy rogue-AP detection (WIDS) and certificate validation on
  supplicants (disable "trust any server certificate").
- Evil-twin demos only in an isolated lab with your own devices.

### 7. Defensive controls to evaluate

| Control | Good | Weak |
| --- | --- | --- |
| Protocol | WPA3-SAE or WPA2-Enterprise with EAP-TLS | WPA2-PSK, WEP |
| Passphrase | 20+ random chars | dictionary word |
| WPS | disabled | enabled |
| Management frames | PMF (802.11w) enabled | disabled |
| Admin | HTTPS, strong password | default creds |
| Firmware | current | years old |
| Guest network | isolated VLAN | same subnet |

### 8. Report

For each finding: SSID/BSSID, evidence (capture hash file, timestamp), impact
(offline crack, credential capture, rogue AP), and remediation.

## Expected outputs

- Survey table (BSSID, channel, encryption, clients observed).
- Captures stored with hashes and timestamps.
- Findings with evidence and remediation.
- A lab log of every command.

## Quality checklist

- [ ] Authorization for the exact BSSID exists.
- [ ] Passive survey before any active frame.
- [ ] Deauth minimal and consented.
- [ ] No production clients disrupted.
- [ ] Captures stored securely; test passwords not reused.
- [ ] Findings mapped to concrete controls.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Testing a neighbour's AP | legal offence | only owned/authorised APs |
| Continuous deauth | disrupts all clients | 2-3 frames max, consented |
| Cracking real user's password | privacy issue | lab/test credentials only |
| Ignoring PMF/WPA3 | wrong conclusion | check beacon capabilities |
| Storing handshakes forever | data risk | retention policy |

## Verification requirements

- Confirm BSSID matches the authorised list before capture.
- Confirm captures are readable (`hcxpcapngtool -o /dev/null` or aircrack).
- Re-test after remediation: WPS disabled, WPA3 enabled, PMF on.

## References

- `../../../references/wifi-lab-checklist.md`
- Imported: `wireless` (kekurttel/pentest-skills, MIT).
- `authorized-engagement-operator`, `recon`.
