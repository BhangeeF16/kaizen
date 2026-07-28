---
id: TEMPLATE-EVENT
title: "[TEMPLATE] Event"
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

# Event Template

Use this template to create a Knowledge Object of type `EVT`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. An `EVT` node holds exactly one domain event and its payload shape — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: EVT-XXX
title: "[EVT-XXX] <event name, past tense>"
type: EVT
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <CMD/ENT IDs this event is emitted by or affects>
last_updated: <date>
---

# <event name, past tense>

<One-sentence description of what happened and why it matters to a consumer.>

## Payload

| Field | Type | Notes |
| --- | --- | --- |
| <field name> | <type> | <meaning, or reference to `[[ENT-XXX]]`> |

## Emitted By

- `[[CMD-XXX]]`

## Consumed By

- <known consumers of this event, if any — a service name or another `[[CMD-XXX]]` it triggers>
```

One event per file. A "created" and an "updated" event on the same entity are two separate `EVT-XXX` files.
