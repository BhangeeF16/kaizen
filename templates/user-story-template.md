---
id: TEMPLATE-USER-STORY
title: "[TEMPLATE] User Story"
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

# User Story Template

Use this template to create a Knowledge Object of type `US`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. A `US` node holds exactly one story: "as a `actor`, I want X, so that Y" — see [Graph Node Schema](graph-schema.md). `actor` is a front-matter field, not a separate node type; do not create an actor taxonomy elsewhere.

```markdown
---
id: US-XXX
title: "[US-XXX] <short story name>"
type: US
status: Requirements
domain: <e.g. checkout, accounting>
actor: <the role or persona telling this story, e.g. "returning customer">
related:
  - <FR/AC/BR IDs this story is realized or governed by>
last_updated: <date>
---

# <short story name>

As a `<actor>`, I want <the capability>, so that <the benefit>.

## Notes

<Any short context needed to understand the story that does not belong in the one-sentence statement above — a constraint, an edge case worth flagging, or a pointer to the `AC` node(s) that will prove it.>
```

One story per file. A feature with three user stories is three separate `US-XXX` files, each linked (via `related:`) to the `FR`/`AC` nodes that formalize and prove it.
