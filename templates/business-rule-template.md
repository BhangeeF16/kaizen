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
  - $root/ai-orchestration/README.md
related:
  - $root/README.md
last_updated: 2026-07-14
---

# Business Rule Template

Use this template to create a Knowledge Object of type `BR`. Copy the shape below (see `product-knowledge/business-rules/BR-001-global-tenant-and-audit-rules.md` for a filled example) — do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type.

```markdown
---
id: BR-XXX
title: "[BR-XXX] <Rule Group Name>"
type: BR
status: Requirements
owner: <owning team or FlockFlow>
priority: <High|Medium|Low>
tags:
  - documentation
  - business-rules
depends_on:
  - $root/ai-orchestration/README.md
related:
  - <capability docs, ADRs, or user stories this rule affects>
last_updated: <date>
---

# <Rule Group Name>

## Rule Statements

- <One durable domain/business rule per bullet — a statement true regardless of implementation, not an engineering constraint.>

## Source

<Where this rule came from — a promoted requirement-register row, a migrated summary, a stakeholder decision — and the date.>
```

Rule Statements must be actual domain or business rules, not engineering constraints ("no MassTransit", "Kafka commands are non-replayable" belong in `architecture/`, never here — see Documentation Standard's Canonical Ownership Rules table).

When Business Analyst files this document via `promote_to_product_knowledge`, use `status: Requirements` (draft) — this document is not yet canonical until Solution Architect's `finalize_promoted_knowledge` step flips it to `status: Approved`.
