---
name: consented-likeness-workflow
description: Use a person's face, voice or body in synthetic media only with documented informed consent - consent scope, capture, storage, revocation and non-sexual creative uses. Use for digital humans, avatars, dubbing or actor-driven characters.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: synthetic-media
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION, ANIMATION_STUDIO]
---

# Consented Likeness Workflow

A likeness is **personal data and a person's identity**. Consent must be informed, specific, revocable and documented - before any capture.

## When to use this skill

- Creating a digital human or avatar of a real person.
- Voice cloning or dubbing with the speaker's agreement.
- Face-tracking a performer for animation.
- A game character based on an actor.
- Any pipeline where a real face/voice drives synthetic output.

## Hard limits

This skill supports **non-sexual, consensual** uses only. It will not help with:
- Sexual or intimate synthetic content of any person.
- Impersonation, fraud, or political deception.
- Using a likeness after consent is revoked.
- Minors' likenesses for anything beyond a guardian-approved, non-sensitive use.

If asked for those, refuse and redirect to an original fictional character or a
licensed stock asset.

## Required inputs

1. The person, their capacity to consent (adult, not coerced).
2. Intended uses, media, audience and distribution.
3. Duration of the project and retention period.
4. Compensation or agreement terms.
5. Capture environment and equipment.
6. Data-protection obligations (GDPR/CCPA or local law).

## Consent record

```yaml
consent_id: consent-0001
person: <name>
date: 2026-12-10
uses:
  - game character "Mara" in Example Game (commercial)
  - marketing trailers for the same game
excluded:
  - sexual or intimate content
  - political endorsements
  - third-party resale
duration: 3 years, renewable
revocation: immediate on written request
compensation: <terms>
technical: face scans 12, voice 20 min, body 5 min
storage: encrypted, access list documented
signature: <signed document path>
```

Consent must be a signed document, not a chat message. For minors, a guardian
signs and the use is narrow.

## Workflow

### 1. Brief the person fully
Explain: what will be captured, what will be generated, where it will appear, who
can access it, how long it is kept, and how to revoke. Let them ask questions.
Withdrawal without penalty must be possible before capture.

### 2. Scope the capture
Capture only what the agreed uses need. Do not collect "extra data for later".

| Modality | Minimum | Notes |
| --- | --- | --- |
| Face | neutral + 5 expressions, 3 angles | good light, no makeup drift |
| Voice | 10-30 min clean speech | varied pace and emotion |
| Body | neutral pose + motion range | depends on use |

### 3. Secure the data
- Encrypted at rest, access-controlled, backed up.
- Named access list.
- Redacted metadata where possible.
- No upload to third-party services not disclosed in the consent.

### 4. Build the asset
- Train/adjust the model only for the consented use.
- Keep the consent id in the asset metadata.
- Test for unintended outputs (other people's faces, unrealistic artefacts).
- Capability limits documented ("this avatar cannot be driven to say arbitrary text").

### 5. Review with the person
Show samples. They can object and request changes. This is a check, not a courtesy.

### 6. Publish with provenance
- Label synthetic ("digital double", "synthetic voice").
- Attach C2PA credentials where possible.
- Do not use the likeness in ads they did not agree to.

### 7. Revocation
On request: stop use, remove from distributions you control, delete or return data according to the agreement and law, and record the action. Existing physical copies and third-party platforms need a documented takedown process.

### 8. Retention and deletion
Delete at the end of the agreed period. Keep only the signed consent record and a deletion log.

## Expected outputs

- Signed consent document with scoped uses and exclusions.
- Capture plan and metadata.
- Secure storage record.
- Asset with embedded consent id.
- Review notes from the person.
- Revocation and deletion procedure.

## Quality checklist

- [ ] Signed, informed consent before capture.
- [ ] Uses and exclusions explicit.
- [ ] Non-sexual scope enforced.
- [ ] Data encrypted and access-listed.
- [ ] Person reviewed samples.
- [ ] Provenance/label attached.
- [ ] Revocation path works.
- [ ] Deletion schedule documented.
- [ ] Minors handled with guardian consent.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Consent by chat message | unverifiable | signed document |
| Open-ended uses | cannot be revoked | specific scope |
| Unencrypted captures | breach | encryption + ACL |
| No review | unpleasant surprise | show samples |
| Ignoring revocation | legal/ethical harm | documented process |
| Using a likeness for sexual content | serious harm - refused | do not |

## Verification requirements

- Consent doc matches the actual uses in the pipeline.
- Access list audited.
- Revocation dry-run performed.
- Outputs labelled and watermarked.

## References

- `synthetic-media-provenance`, `synthetic-media-detection`,
  `character-consistency-director`.
