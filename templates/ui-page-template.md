---
id: TEMPLATE-UI-PAGE
title: "[TEMPLATE] UI Page"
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

# UI Page Template

Use this template to create a Knowledge Object of type `PAGE`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. A `PAGE` node holds exactly one UI page contract — see [Graph Node Schema](graph-schema.md).

```markdown
---
id: PAGE-XXX
title: "[PAGE-XXX] <page name>"
type: PAGE
status: Requirements
domain: <e.g. checkout, accounting>
related:
  - <COMP/US/FLOW IDs this page is composed of or realizes>
last_updated: <date>
---

# <page name>

<One-sentence description of this page's purpose and who reaches it.>

## Route

<The URL path or navigation entry point.>

## Composition

- `[[COMP-XXX]]` — <role this component plays on the page>

## Access

<Who can reach this page — a role, a permission, or "public".>

## Empty / Error States

- <state> -> <what the user sees>
```

One page per file. A wizard with five steps is one `PAGE` node per step if each step is independently addressable, or one `PAGE` node total if the steps are just component states — use judgment, keep the granularity matching how the page is actually navigated.
