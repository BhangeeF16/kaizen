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
  - $root/ai-orchestration/standards/documentation-standard.md
related:
  - $root/ai-orchestration/README.md
last_updated: 2026-07-09
---

# Templates

This directory holds reusable Knowledge Object templates. Each template is the starting skeleton (Purpose / Scope / Canonical Content / Relationships / Validation) for creating a new document of that type, per [Documentation Standard](../standards/documentation-standard.md)'s approved type taxonomy. Do not add a new template unless a corresponding type is approved there first.

## Index

| Template                                                           | Purpose                                              | Status   |
| ------------------------------------------------------------------ | ---------------------------------------------------- | -------- |
| [acceptance-criteria-template.md](acceptance-criteria-template.md) | Skeleton for an `AC` acceptance-criteria document    | Approved |
| [adr-template.md](adr-template.md)                                 | Skeleton for an `ADR` decision record                | Approved |
| [api-template.md](api-template.md)                                 | Skeleton for an `API` reference document             | Approved |
| [business-rule-template.md](business-rule-template.md)             | Skeleton for a `BR` business-rule document           | Approved |
| [capability-template.md](capability-template.md)                   | Skeleton for a `CAP` capability document             | Approved |
| [command-template.md](command-template.md)                         | Skeleton for a `CMD` command document                | Approved |
| [event-template.md](event-template.md)                             | Skeleton for an `EVT` event document                 | Approved |
| [feature-template.md](feature-template.md)                         | Skeleton for a `FEAT` feature document               | Approved |
| [implementation-plan-template.md](implementation-plan-template.md) | Skeleton for a `PLAN` implementation-plan document   | Approved |
| [integration-template.md](integration-template.md)                 | Skeleton for an `INT` integration-reference document | Approved |
| [query-template.md](query-template.md)                             | Skeleton for a `QRY` query document                  | Approved |
| [question-template.md](question-template.md)                       | Skeleton for a `QST` open-question document          | Approved |
| [roadmap-template.md](roadmap-template.md)                         | Skeleton for an `RMAP` roadmap document              | Approved |
| [test-strategy-template.md](test-strategy-template.md)             | Skeleton for a `TEST` test-strategy document         | Approved |
| [ui-component-template.md](ui-component-template.md)               | Skeleton for a `COMP` UI-component document          | Approved |
| [ui-page-template.md](ui-page-template.md)                         | Skeleton for a `PAGE` UI-page document               | Approved |
| [user-flow-template.md](user-flow-template.md)                     | Skeleton for a `FLOW` user-flow document             | Approved |
| [process-state-template.yaml](process-state-template.yaml)         | Skeleton for a process's state memory                | Approved |
| [stage-state-template.yaml](stage-state-template.yaml)             | Skeleton for a process's -> stage's state memory     | Approved |

## Usage Rule

Copy the matching template, fill every section, and give the new file real front matter (`id`, `title`, `type`, `status`, `owner`, `priority`, `tags`, `depends_on`, `related`, `last_updated`) before treating it as an active Knowledge Object. Do not leave placeholder text such as "Write the source-of-truth content here" in an active document.
