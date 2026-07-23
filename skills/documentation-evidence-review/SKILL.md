---
name: documentation-evidence-review
description: "Use when a verified slice's documentation changes must be independently validated: metadata validation, link validation, and search-index evidence for every doc the slice changed. This is the documentation_evidence_review action of the verification stretch — one Agent-tool dispatch with subagent_type documentation-steward — the verification judge of documentation-update's earlier work, not a second editing pass."
---

# Documentation Evidence Review

Validate the changed documentation mechanically. A visually clean doc with broken metadata or a dangling link has not passed.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: documentation-steward`. The dispatch prompt must explicitly instruct the subagent not to expand scope beyond proving the existing work.

## Required inputs

- The changed docs.

## Required outputs (all mandatory)

- Metadata validation — front matter present and valid on every changed doc.
- Link validation — no changed doc leaves a dangling reference, and no active reference to a moved/deleted path remains unrepaired.
- Search-index evidence — the refresh ran for meaningful changes, or the reason it could not is recorded explicitly.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
