---
id: TEMPLATE-COMMAND
title: "[TEMPLATE] Command"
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

# Command Template

Use this template to create a Knowledge Object of type `CMD`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. A `CMD` node holds exactly one write-command contract — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: CMD-XXX
title: "[CMD-XXX] <command name>"
type: CMD
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <FR/ENT/EVT IDs this command realizes, writes to, or emits>
last_updated: <date>
---

# <command name>

<One-sentence description of the intent this command carries out.>

## Payload

| Field | Type | Constraints |
| --- | --- | --- |
| <field name> | <type> | <required, format, valid range> |

## Preconditions

- <What must already be true for this command to be accepted.>

## Effects

- <What state changes as a result — which `[[ENT-XXX]]` rows, which `[[EVT-XXX]]` this command emits.>

## Failure Modes

- <condition> -> <the error/rejection behavior>
```

One command per file. A "create" and an "update" on the same entity are two separate `CMD-XXX` files.
