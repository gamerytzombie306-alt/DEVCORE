---
name: synthetic-media-provenance
description: Record and verify provenance for AI-generated and edited media - content credentials (C2PA), watermarks, manifests, signatures and disclosure. Use when publishing synthetic media, building a generation pipeline, or verifying where an image or video came from.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: synthetic-media
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION, AI_ENGINEERING]
---

# Synthetic Media Provenance

Provenance answers: **where did this come from, what was changed, and who says so?** It is a chain of signed claims, not a single watermark.

## When to use this skill

- Publishing AI-generated or AI-edited images/video/audio.
- Building a generation pipeline that must attach credentials.
- Verifying a file that claims to be camera-original.
- Preparing disclosure for a platform.
- Auditing a deepfake-detection claim.

## Required inputs

1. The media and every processing step applied.
2. Tools and models used (names and versions).
3. Who edited it and when.
4. Platform disclosure requirements.
5. Rights: whose likeness/voice/content is in it, with consent records.

## The provenance stack

| Layer | What it does | Fragile? |
| --- | --- | --- |
| C2PA Content Credentials | signed manifest embedded in the file | survives some edits, stripped by re-encode |
| Invisible watermark | statistical signal in pixels/audio | survives compression, not crop |
| Visible label | "AI-generated" on screen | always visible, removable |
| Metadata (EXIF/XMP) | tool and timestamp | trivially stripped |
| Platform disclosure | checkbox at upload | depends on the uploader |
| Public registry / hash | independent record | needs an anchor |

No single layer is sufficient. Use several.

## Workflow

### 1. Record the production manifest

```json
{
  "asset": "trailer-v3.mp4",
  "sha256": "...",
  "created": "2026-12-10T12:00:00Z",
  "creator": "Example Studio",
  "steps": [
    {"tool": "Blender", "version": "5.3", "action": "render"},
    {"tool": "image-model-x", "version": "2.1", "action": "background generation", "prompt": "..."},
    {"tool": "ffmpeg", "version": "7.1", "action": "encode"}
  ],
  "synthetic": true,
  "likeness_consent": "consent-0001.pdf",
  "disclosure": "AI-assisted animation; characters are fictional."
}
```

### 2. Attach Content Credentials

```bash
# example with c2patool
c2patool asset.mp4 -m manifest.json -o signed.mp4
# verify
c2patool signed.mp4 --info
```
The manifest includes assertions (actions, trained algorithm, author) and is signed
by a certificate. Self-signed is weaker than a recognised trust list, but better
than nothing.

### 3. Add an invisible watermark (where supported)

- Use the provider's watermarking option when generating.
- Record which watermark and how to detect it.
- Test that it survives your encode pipeline (it often does not).

### 4. Apply visible disclosure

- On-screen label when the content could be mistaken for real footage.
- Caption text: "AI-assisted" vs "AI-generated" vs "fully synthetic" - be precise.
- Voice: label synthetic narration in the description.

### 5. Preserve through the pipeline

Every re-encode can strip credentials. Verify at the end:
```bash
c2patool final.mp4 --info || echo "credentials lost - reattach at export"
exiftool final.mp4 | head -30
```
Add a final signing step after the last encode.

### 6. Publish a registry entry

Record `sha256`, date, creator, manifest in a public or private registry. This
anchors the file even if the embedded credentials are stripped.

### 7. Disclosure rules
- Platform rules (YouTube, TikTok, Instagram, Roblox) may require a checkbox.
- Advertising and political content have stricter requirements.
- Do not remove someone else's credentials or watermark.
- Do not present synthetic media as real, even as a joke, if it could mislead.

### 8. Verify incoming media

```bash
c2patool suspect.jpg --info          # manifest and signer
exiftool suspect.jpg                # software tags, timestamps
ffprobe suspect.mp4                 # encoder, creation time
sha256sum suspect.*                 # compare with a registry
```
A missing manifest proves nothing (most cameras and editors do not sign). Present
verification as "supported by X", not "proven real".

## Expected outputs

- Production manifest.
- Signed credentials attached to the final asset.
- Watermark status (applied / verified / unavailable).
- Visible disclosure text.
- Registry entry with hash.
- Verification notes for any incoming asset.

## Quality checklist

- [ ] Every generation and edit step recorded.
- [ ] Credentials attached after the final encode.
- [ ] Verification run on the delivered file.
- [ ] Disclosure text accurate.
- [ ] Consent records for any likeness/voice.
- [ ] No third-party watermark removed.
- [ ] Registry hash matches.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Signing before the last encode | credentials stripped | sign at the end |
| Relying on EXIF | gone after upload | C2PA + registry |
| Overclaiming "verified authentic" | false assurance | "no manifest found" is the correct statement |
| Removing a watermark | trust violation | never |
| No consent record | serious harm | signed consent |

## Verification requirements

- `c2patool` verification on the final file.
- Hash matches the registry.
- Disclosure matches the actual level of synthesis.
- Consent document exists and matches the person.

## References

- `../../../references/provenance-manifest.md`
- `consented-likeness-workflow`, `synthetic-media-detection`,
  `character-consistency-director`.
