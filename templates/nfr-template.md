---
id: TEMPLATE-NFR
title: "[TEMPLATE] Non-Functional Requirement"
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

# Non-Functional Requirement Template

Use this template to create a Knowledge Object of type `NFR`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `NFR` node holds exactly one measurable quality constraint, stated as a threshold plus the condition it applies under — see [Graph Node Schema](graph-schema.md). "The system should be fast" is not an `NFR`; "p95 checkout latency <= 400ms under 200 concurrent requests" is.

```markdown
---
id: NFR-XXX
title: "[NFR-XXX] <short constraint name>"
type: NFR
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <FR/ADR/COMP IDs this constraint applies to>
last_updated: <date>
---

# <short constraint name>

<Metric> <= or >= <threshold>, <the condition it must hold under — load, environment, dataset size, or similar>.

## Rationale

<Why this threshold specifically — a contractual SLA, a prior incident, a platform limit — not a made-up round number.>

## Measurement

<How this constraint is actually measured or tested — the tool, the environment, the query.>
```

One constraint per file. A performance budget with a latency target and a throughput target is two separate `NFR-XXX` files, not one file with two numbers.
