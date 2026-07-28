---
id: GUIDE-TEMPLATES-README
title: "[GUIDE] Templates Index"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - templates
depends_on:
  - $root/skills/documentation-standards/documentation-standard.md
related:
  - $root/README.md
last_updated: 2026-07-28
---

# Templates

This directory holds reusable Knowledge Object templates. Fifteen templates are graph-node templates — each is the skeleton for one atomic node under `graph/nodes/<type>/<ID>.md`, per [Graph Node Schema](graph-schema.md); their inner fenced example carries the seven-field graph front matter (`id`, `title`, `type`, `status`, `domain`, `related`, `last_updated`, plus optional `superseded_by`). Four templates (`implementation-plan-template.md`, `query-template.md`, `roadmap-template.md`, `test-strategy-template.md`) are non-graph documentation objects, unchanged, following the older Purpose / Scope / Canonical Content / Relationships / Validation shell and field set per [Documentation Standard](../skills/documentation-standards/documentation-standard.md)'s approved type taxonomy. Do not add a new template unless a corresponding type is approved there first.

## Index

| Template                                                           | Purpose                                                         | Status   |
| ------------------------------------------------------------------ | ---------------------------------------------------------------- | -------- |
| [acceptance-criteria-template.md](acceptance-criteria-template.md) | Graph — skeleton for an `AC` Given/When/Then scenario             | Approved |
| [adr-template.md](adr-template.md)                                 | Graph — skeleton for an `ADR` decision record                     | Approved |
| [api-template.md](api-template.md)                                 | Graph — skeleton for an `API` endpoint contract                   | Approved |
| [business-rule-template.md](business-rule-template.md)             | Graph — skeleton for a `BR` single rule statement                 | Approved |
| [command-template.md](command-template.md)                         | Graph — skeleton for a `CMD` write-command contract               | Approved |
| [entity-template.md](entity-template.md)                           | Graph — skeleton for an `ENT` data entity                         | Approved |
| [event-template.md](event-template.md)                             | Graph — skeleton for an `EVT` domain event                        | Approved |
| [implementation-plan-template.md](implementation-plan-template.md) | Non-graph — skeleton for a `PLAN` implementation-plan document    | Approved |
| [integration-template.md](integration-template.md)                 | Graph — skeleton for an `INT` external-integration contract       | Approved |
| [nfr-template.md](nfr-template.md)                                 | Graph — skeleton for an `NFR` measurable quality constraint       | Approved |
| [query-template.md](query-template.md)                             | Non-graph — skeleton for a `QRY` query document                   | Approved |
| [question-template.md](question-template.md)                       | Graph — skeleton for a `QST` single open question                 | Approved |
| [requirement-template.md](requirement-template.md)                 | Graph — skeleton for an `FR` single system behavior                | Approved |
| [roadmap-template.md](roadmap-template.md)                         | Non-graph — skeleton for an `RMAP` roadmap document                | Approved |
| [test-strategy-template.md](test-strategy-template.md)             | Non-graph — skeleton for a `TEST` test-strategy document          | Approved |
| [ui-component-template.md](ui-component-template.md)               | Graph — skeleton for a `COMP` UI-component contract               | Approved |
| [ui-page-template.md](ui-page-template.md)                         | Graph — skeleton for a `PAGE` UI-page contract                    | Approved |
| [user-flow-template.md](user-flow-template.md)                     | Graph — skeleton for a `FLOW` diagram                             | Approved |
| [user-story-template.md](user-story-template.md)                   | Graph — skeleton for a `US` single user story                     | Approved |

## Usage Rule

For a graph-node type (the fifteen above marked "Graph"), copy the matching template's inner fenced example, fill every field and section, allocate the id only via `kaizen graph new` (never hand-pick it), and give the new file real front matter (`id`, `title`, `type`, `status`, `domain`, `related`, `last_updated`, plus `superseded_by` only when `status: Deprecated`) before treating it as an active node — see [Graph Node Schema](graph-schema.md). For a non-graph type (the four above marked "Non-graph"), copy the template, fill every section, and give the new file real front matter (`id`, `title`, `type`, `status`, `owner`, `priority`, `tags`, `depends_on`, `related`, `last_updated`) per the older Documentation Standard field set. In both cases, do not leave placeholder text such as "Write the source-of-truth content here" in an active document.
