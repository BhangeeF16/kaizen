---
id: TEMPLATE-USER-FLOW
title: "[TEMPLATE] User Flow"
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

# User Flow Template

Use this template to create a Knowledge Object of type `FLOW`. Do not use the generic Purpose/Scope/Canonical Content/Relationships/Validation shell for this type. A `FLOW` node holds exactly one diagram — see [Graph Node Schema](graph-schema.md) for the full diagram standard. `format: mermaid` is preferred and default; use `format: drawio` only when mermaid genuinely cannot express the layout.

Mermaid form (default — copy this):

```markdown
---
id: FLOW-XXX
title: "[FLOW-XXX] <flow name>"
type: FLOW
status: Requirements
domain: <e.g. checkout, accounting>
diagram_kind: <sequence | erd | architecture | flowchart | other>
format: mermaid
related:
  - <PAGE/API/CMD/EVT IDs this flow walks through>
last_updated: <date>
---

# <flow name>

<One-sentence description of what this flow shows and when it applies.>

\`\`\`mermaid
sequenceDiagram
    participant A as <actor>
    participant B as <system>
    A->>B: <step>
    B-->>A: <step>
\`\`\`
```

Drawio form (escape hatch only):

```markdown
---
id: FLOW-XXX
title: "[FLOW-XXX] <flow name>"
type: FLOW
status: Requirements
domain: <e.g. checkout, accounting>
diagram_kind: <sequence | erd | architecture | flowchart | other>
format: drawio
source: <sibling>.drawio
related:
  - <PAGE/API/CMD/EVT IDs this flow walks through>
last_updated: <date>
---

# <flow name>

<Mandatory prose summary of what the diagram shows — without this, the diagram is opaque to an agent.>

![<flow name>](<sibling>.svg)
```

A `drawio`-format node must keep the exported `.svg` next to the `.drawio` source in sync (drawio's own "always export as" setting) and the prose summary is not optional — it is what makes the node's content usable by an agent that cannot render the `.svg`.
