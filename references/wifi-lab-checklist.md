# Wi-Fi Lab Checklist

## Authorization
- [ ] Written permission naming SSID/BSSID.
- [ ] Owner aware clients may disconnect.
- [ ] Local radio laws considered.

## Equipment
- [ ] Adapter supports monitor mode + injection (chipset verified).
- [ ] Driver installed and stable.
- [ ] Backup network for your own remote access.
- [ ] Lab AP you control, or a maintenance window.

## Environment
- [ ] Test clients only.
- [ ] Signal confined (low power, shielded room if possible).
- [ ] No production traffic during capture.

## Capture
- [ ] Passive survey first (airodump-ng).
- [ ] Record: BSSID, channel, encryption, clients.
- [ ] PMKID first (no deauth needed).
- [ ] Handshake only with consent; 2-3 deauth frames max.
- [ ] Captures hashed and stored.

## Testing
- [ ] WPS status checked (wash).
- [ ] Password strength tested against a lab wordlist only.
- [ ] WPA3/PMF capabilities recorded.
- [ ] Enterprise 802.1X tested only with provided test credentials.

## Reporting
- [ ] Finding: weak passphrase / WPS / WPA2-only / no PMF / rogue AP risk.
- [ ] Evidence: capture file hash + timestamp.
- [ ] Remediation: WPA3, long passphrase, WPS off, PMF on, firmware update.
- [ ] Re-test after changes.
