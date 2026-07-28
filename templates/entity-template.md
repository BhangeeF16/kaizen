---
id: TEMPLATE-ENTITY
title: "[TEMPLATE] Entity"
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

# Entity Template

Use this template to create a Knowledge Object of type `ENT`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `ENT` node holds exactly one data entity or table: its fields, and any foreign keys expressed as `[[ID]]` links to the `ENT` node they reference — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: ENT-XXX
title: "[ENT-XXX] <entity name>"
type: ENT
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <FR/API/COMP IDs that read or write this entity>
last_updated: <date>
---

# <entity name>

<One-sentence description of what this entity represents.>

## Fields

| Field | Type | Constraints |
| --- | --- | --- |
| <field name> | <type> | <required, unique, default, etc.> |

## Foreign Keys

- <field name> references `[[ENT-YYY]]` (<the referenced entity's name>)

## Notes

<Anything else load-bearing — an index needed for a known query pattern, a soft-delete convention, a partitioning key.>
```

One entity per file. A schema with four tables is four separate `ENT-XXX` files, cross-linked via the Foreign Keys section's `[[ID]]` links, never one file describing the whole schema.
