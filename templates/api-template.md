---
id: TEMPLATE-API
title: "[TEMPLATE] API"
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

# API Template

Use this template to create a Knowledge Object of type `API`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `API` node holds exactly one endpoint/operation contract — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: API-XXX
title: "[API-XXX] <verb + resource, e.g. Create Invoice>"
type: API
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <CMD/ENT/FR IDs this endpoint realizes or reads/writes>
last_updated: <date>
---

# <verb + resource>

`<METHOD> <path>`

<One-sentence description of what this endpoint does.>

## Request

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| <field name> | <type> | <yes/no> | <meaning, format> |

## Response

| Field | Type | Notes |
| --- | --- | --- |
| <field name> | <type> | <meaning, or reference to `[[ENT-XXX]]`> |

## Errors

| Status | Condition |
| --- | --- |
| <e.g. 404> | <condition> |

## Authorization

<Who/what can call this endpoint — a role, a scope, or "public".>
```

One endpoint per file. A resource's `GET`, `POST`, and `DELETE` are three separate `API-XXX` files, cross-linked to the same `[[ENT-XXX]]`.
