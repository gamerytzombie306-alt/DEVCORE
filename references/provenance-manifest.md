# Provenance Manifest

## Manifest

```json
{
  "asset": "trailer-v3.mp4",
  "sha256": "<hash of the final file>",
  "created": "2026-12-10T12:00:00Z",
  "creator": "Example Studio",
  "synthetic": true,
  "disclosure": "AI-assisted animation; characters are fictional.",
  "likeness_consent": null,
  "steps": [
    {"tool": "Blender", "version": "5.3", "action": "render"},
    {"tool": "image-model-x", "version": "2.1", "action": "background generation"},
    {"tool": "ffmpeg", "version": "9.1", "action": "encode"}
  ]
}
```

## Layers

| Layer | Tool | Survives re-encode? | Notes |
| --- | --- | --- | --- |
| C2PA Content Credentials | `c2patool` | sometimes | re-sign after the final encode |
| Invisible watermark | provider option | often | verify after encode |
| Visible label | editor | always | "AI-assisted" / "synthetic" |
| EXIF/XMP | camera/editor | rarely | never rely on it |
| Registry hash | your own record | always | anchors the file |

## Commands

```bash
c2patool asset.mp4 -m manifest.json -o signed.mp4
c2patool signed.mp4 --info
exiftool signed.mp4 | head -30
sha256sum signed.mp4
ffprobe -v error -show_entries format_tags -of json signed.mp4
```

## Disclosure wording

| Level | Text |
| --- | --- |
| Fully synthetic | "AI-generated video. Not real footage." |
| AI-assisted | "AI-assisted animation. Human-directed." |
| Voice only | "Synthetic voice." |
| Edited | "Edited; original footage from <source>." |

## Rules

- Sign after the last encode.
- Never remove another creator's credentials or watermark.
- Keep the manifest with the project files and a hash in a registry.
- Consent records are referenced by id, not embedded personal data.
- A missing manifest proves nothing about authenticity (most cameras do not sign).
