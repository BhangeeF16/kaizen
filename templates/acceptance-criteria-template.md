---
id: TEMPLATE-ACCEPTANCE-CRITERIA
title: "[TEMPLATE] Acceptance Criteria"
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

# Acceptance Criteria Template

Use this template to create a Knowledge Object of type `AC`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `AC` node holds exactly one Given/When/Then scenario — see [Graph Node Schema](graph-schema.md). A requirement with four scenarios (happy path plus three edge cases) is four separate `AC-XXX` files, each linked back to the `FR`/`US` it proves.

```markdown
---
id: AC-XXX
title: "[AC-XXX] <short scenario name>"
type: AC
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <the FR/US ID this scenario proves>
last_updated: <date>
---

# <short scenario name>

Given <the starting state>,
when <the action taken>,
then <the observable, verifiable outcome>.

## Evidence

<Left blank until proven. Once a run produces evidence, link it here as a normal path/URL under that run's own workspace — never a graph node id, since this section records a specific run's proof, not a durable fact.>
```

One scenario per file. Do not combine a happy-path and an edge-case scenario into one file's body; link both back to the same `FR`/`US` via `related:` instead.
