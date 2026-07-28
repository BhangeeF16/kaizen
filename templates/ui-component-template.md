---
id: TEMPLATE-UI-COMPONENT
title: "[TEMPLATE] UI Component"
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

# UI Component Template

Use this template to create a Knowledge Object of type `COMP`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. A `COMP` node holds exactly one UI component contract — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: COMP-XXX
title: "[COMP-XXX] <component name>"
type: COMP
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <PAGE/API/US IDs this component appears on or is driven by>
last_updated: <date>
---

# <component name>

<One-sentence description of what this component is and where it appears.>

## Props / Inputs

| Prop | Type | Required | Notes |
| --- | --- | --- | --- |
| <prop name> | <type> | <yes/no> | <meaning, default> |

## States

- <e.g. loading, empty, error, populated — each with the visible difference>

## Behavior

- <interaction> -> <resulting behavior, or the `[[API-XXX]]`/`[[CMD-XXX]]` it calls>
```

One component per file. A form with three independent sub-widgets worth reusing elsewhere is one `COMP` node per reusable sub-widget, not one file describing the whole form.
