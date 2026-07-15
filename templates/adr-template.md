---
id: TEMPLATE-ADR
title: "[TEMPLATE] Adr"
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

# ADR Template

Use this template to create a Knowledge Object of type `ADR` (or `DEC` for a non-architectural decision). Copy the shape below (see `product-knowledge/decisions/ADR-001-backend-only-dotnet-azure-functions.md` for a filled example) — do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type.

```markdown
---
id: ADR-XXX
title: "ADR-XXX: <Decision Title>"
type: ADR
status: Requirements
owner: <owning team or FlockFlow>
priority: <High|Medium|Low>
tags:
  - documentation
  - decision
depends_on:
  - $root/ai-orchestration/README.md
related:
  - <capability docs, business rules, or other ADRs this decision affects or supersedes>
last_updated: <date>
---

# ADR-XXX: <Decision Title>

## Status

<Approved | Superseded by ADR-YYY | Deprecated — plus the date and reason if not Approved.>

## Date

<When this decision was made or, if migrated from an earlier document, when it was extracted.>

## Context

<The problem or requirement-register row that forced this decision, in 1-3 sentences.>

## Decision

<The decision itself, stated as a fact, not a recommendation.>

## Alternatives Considered

<What else was considered and why it was rejected — required unless the decision was truly the only option.>

## Consequences

- <What this decision commits the product to, including anything that becomes historical/deprecated as a result.>
```

When Business Analyst files this document via `promote_to_product_knowledge`, use front-matter `status: Requirements` (draft) — this decision is not yet canonical until Solution Architect's `finalize_promoted_knowledge` step flips it to `status: Approved`. This is separate from the in-body `## Status` section, which tracks supersession/deprecation of an already-canonical decision, not the draft/approval workflow.
