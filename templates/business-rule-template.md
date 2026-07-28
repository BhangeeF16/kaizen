---
id: TEMPLATE-BUSINESS-RULE
title: "[TEMPLATE] Business Rule"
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

# Business Rule Template

Use this template to create a Knowledge Object of type `BR`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. A `BR` node is one atomic fact: one rule statement, a declarative sentence true regardless of implementation — see [Graph Node Schema](graph-schema.md). A rule group with three rules is three separate `BR-XXX` files, never one file with three bullets.

```markdown
---
id: BR-XXX
title: "[BR-XXX] <short rule name>"
type: BR
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <IDs this rule affects or depends on>
last_updated: <date>
---

# <short rule name>

<One declarative sentence stating the rule, true regardless of implementation. Not an engineering constraint — "no MassTransit", "Kafka commands are non-replayable" belong in an ADR or architecture doc, never here.>

## Source

<Where this rule came from — a promoted requirement-register row, a migrated summary, a stakeholder decision — and the date.>
```

Use `status: Requirements` when Business Analyst first files this node via `promote_to_product_knowledge`; Solution Architect's `finalize_promoted_knowledge` step flips it to `status: Approved` once canonical. To retire a rule, never delete the file: set `status: Deprecated` and `superseded_by: <ID>` on it instead.
