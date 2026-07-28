---
id: TEMPLATE-REQUIREMENT
title: "[TEMPLATE] Requirement"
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

# Requirement Template

Use this template to create a Knowledge Object of type `FR`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `FR` node holds exactly one system behavior, stated "system shall/must X" — see [Graph Node Schema](graph-schema.md). A feature with five behaviors is five separate `FR-XXX` files, never one file enumerating five.

```markdown
---
id: FR-XXX
title: "[FR-XXX] <short behavior name>"
type: FR
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <US/BR/AC IDs this requirement realizes, is governed by, or is proven by>
last_updated: <date>
---

# <short behavior name>

The system shall <one specific, testable behavior stated as an obligation — "must", not "should" or "may">.

## Source

<Where this requirement came from — a promoted requirement-register row, a stakeholder decision, a migrated summary — and the date.>
```

Use `status: Requirements` when Business Analyst first files this node; Solution Architect's `finalize_promoted_knowledge` step flips it to `status: Approved` once canonical, and later to `status: Implementation`/`Completed` as delivery proceeds. Every `FR` should eventually have at least one `AC` node linked back to it proving the behavior.
