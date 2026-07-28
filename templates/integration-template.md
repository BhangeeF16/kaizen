---
id: TEMPLATE-INTEGRATION
title: "[TEMPLATE] Integration"
type: TEMPLATE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - template
depends_on:
  - $root/README.md
related:
  - $root/README.md
last_updated: 2026-07-28
---

# Integration Template

Use this template to create a Knowledge Object of type `INT`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `INT` node holds exactly one external integration contract — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: INT-XXX
title: "[INT-XXX] <external system name>"
type: INT
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <FR/API/CMD IDs that depend on this integration>
last_updated: <date>
---

# <external system name>

<One-sentence description of what this external system provides and why the product depends on it.>

## Contract

<The actual interface used — endpoint, SDK method, or protocol — and the shape of data exchanged.>

## Authentication

<How the product authenticates to this system, in terms of the mechanism, not the actual secret value.>

## Failure Handling

<What happens when this integration is unavailable or returns an error — degrade, retry, queue, fail the request.>

## Owner

<Which team or vendor contact owns this integration on the external side, if known.>
```

One external system per file. A vendor exposing both a payments API and a webhook callback is one `INT` node if both are the same contract, or two if they are genuinely independent failure domains — use judgment, but never merge two unrelated vendors into one file.
