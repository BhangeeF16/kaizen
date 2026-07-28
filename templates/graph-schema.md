# Graph Node Schema

This document is the canonical reference for kaizen's graph-native knowledge layer. Every node template
in `templates/`, `bin/kaizen_graph.py`, `skills/write-document/SKILL.md`, and
`bin/check-doc-quality-gates.py` builds to this spec — do not re-derive field lists or the id format
independently elsewhere.

A **node** is one atomic fact: one Markdown file with YAML front matter, under
`<knowledge-graph path>/nodes/<type>/<ID>.md` (the knowledge-graph path is whatever a deploying
project recorded at `init-workspace` time — see `skills/init-workspace/SKILL.md`). Atomicity means
exactly one fact per file, never a collection of related facts under one id.

## Node types

Fifteen node types exist. Each type's body holds exactly the one thing described below — nothing more.

| Type | One instance of the body is... |
| --- | --- |
| `BR` | one rule statement, a declarative sentence |
| `FR` | one system behavior, "system shall/must X" |
| `NFR` | one measurable quality constraint, "X <= threshold, condition" |
| `ADR` | Context/Decision/Alternatives/Consequences (richer, already-proven shape, unchanged) |
| `US` | "as a `actor`, I want X, so that Y" — one story; `actor` is a field, not a node type |
| `QST` | one open question; resolution is `status` + `resolved_by` fields, not prose history |
| `AC` | one Given/When/Then scenario |
| `FLOW` | one diagram, mermaid preferred (embedded fenced block) or drawio (escape hatch) |
| `API` | one endpoint/operation contract |
| `EVT` | one domain event, its payload shape |
| `CMD` | one write-command contract |
| `ENT` | one data entity/table: fields plus foreign keys as `[[link]]`s |
| `COMP` | one UI component contract |
| `PAGE` | one UI page contract |
| `INT` | one external integration contract |

`RMAP` (roadmap) and `TEST` (test plan) are explicitly excluded from the graph. A roadmap view is
regenerable on demand via `kaizen graph query --type FR --status Requirements`-style filters instead
of being authored and maintained as its own node. A test plan belongs in a run's own `verification/`
workspace folder (see `skills/delivery-governance/delivery-governance.md`) — it is run-scoped evidence,
not a durable cross-run fact.

## Required front matter

Every node file's front matter carries exactly these fields:

    id: <TYPE>-<4-digit sequence>
    title: <one-line title>
    type: <one of the fifteen type codes above>
    status: <one of the nine AGENTS.md lifecycle statuses>
    domain: <free-text product vocabulary, e.g. checkout, accounting>
    related: [<ID>, <ID>, ...]
    last_updated: <YYYY-MM-DD>

`superseded_by: <ID>` is optional, present only when `status: Deprecated`.

This deliberately drops `owner`, `priority`, `tags`, and `depends_on` from the field set used by the
current (pre-graph) templates, and adds `domain`. `domain` replaces the retired `capability` (`CAP`)
node type as the grouping/filtering mechanism — see this plan's Decision Log
(`.agent/kaizen-knowledge-graph.execplan.md`) for why `CAP` was dropped. `owner`/`priority`/`tags` are
process metadata that belongs to a run's own tracking, not a durable fact; `depends_on` is subsumed by
the generic `related:` link list below.

## Id format and allocation

An id is `<TYPE>-<4-digit sequence>` (for example `BR-0001`, `BR-0002`, `FR-0014`). The sequence is
per-type, starts at `0001`, and is always allocated by `kaizen graph new` (via
`bin/kaizen_graph.py`'s `allocate_id`) reading the highest existing sequence number for that type out
of `graph/index.json` — never hand-picked, never derived from a heading's text (a heading-slug id
breaks the moment the heading text changes, which is exactly the fragility a real deploying project's
existing `FR-ACC-###` ids already had).

## Status lifecycle

Every node reuses, unchanged, the nine-value Lifecycle Statuses enum already defined in this
repository's own `AGENTS.md`: `Idea, Discovery, Requirements, Design, Approved, Implementation,
Completed, Deprecated, Archived`. A new node defaults to `status: Requirements`. No separate,
graph-specific status vocabulary exists.

**Supersession** — one node replacing another of the same type — is a front-matter fact only, never a
link: set `status: Deprecated` and `superseded_by: <ID>` on the superseded node. This field pair is
available on every node type. A superseded node's file is never deleted.

## Links

Edges between nodes are generic, untyped `[[ID]]` wikilinks only — written either in a node's
front-matter `related:` list, or typed directly inline in its body prose (for example, "as required by
`[[BR-014]]`" in a sentence). There is no typed edge vocabulary (no `governed_by`, `decided_by`,
`requires`, and so on). Meaning comes entirely from the *linked* node's own `type:` field, read at
query time — a linked `ADR` answers "why," a linked `FLOW` answers "how," the node's own body is
always "what."

`kaizen graph context <id>` assembles this bundle by walking both outgoing links (this node's own
`related:` list and any inline `[[ID]]` mentions in its body) and incoming links (other nodes that
point at this one, read from the generated `graph/edges.jsonl` cache) — not outgoing-only, since the
common real case is reversed (an `AC` node typically links to the `FR` it validates, not the other way
around). A `Deprecated` linked node is surfaced explicitly with its status and `superseded_by`, never
silently included as if current.

## Diagram standard (`FLOW` nodes)

A `FLOW` node carries two extra required fields: `diagram_kind` (one of `sequence`, `erd`,
`architecture`, `flowchart`, `other`) and `format` (`mermaid` or `drawio`).

`format: mermaid` is preferred and default: a fenced ` ```mermaid ` block embedded directly in the
node's body. This is plain text — git-diffable, no extra files — and directly agent-readable, since an
agent gets the diagram's actual semantic content by reading the node with no rendering step.

`format: drawio` is an escape hatch only, for layouts mermaid genuinely cannot express. A
`drawio`-format node must carry a `source:` field pointing at a sibling `.drawio` file, must keep an
exported `.svg` alongside it (kept in sync via drawio's own "always export as" setting), and its body
must carry a short prose summary of what the diagram shows. That summary is not optional: a
`.drawio`/`.svg` pair is opaque to an agent the way mermaid text is not, and without the summary a
drawio-format node contributes nothing to `context`-time bundle assembly.

## The one-way reference rule (enforced, not just advised)

A run workspace (`.kaizen/runs/<run-id>/`, see `skills/delivery-governance/delivery-governance.md`)
may freely link *into* the graph by node id. The graph must never reference a run, by any means, ever
— not in a `related:` entry, not in an inline `[[ID]]`-shaped mention, not in a plain field value. A
fact that referenced a specific run would go stale or become confusing the moment that run finished.

This is mechanically enforced, not left to convention: every `bin/kaizen_graph.py` function that writes
a field value, a related-id, or a body value calls `_reject_run_reference(value)` before any disk
write happens. `_reject_run_reference` raises `ValueError` if the value matches a run-id-shaped pattern
or contains `"runs/"` anywhere in it. A rejected write makes no change to any file or index — the
caller sees a non-zero exit and an error naming the rejected value.
