---
id: GUIDE-STAGE-DEFINITIONS
title: "[GUIDE] Stage Definitions"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - governance
  - stages
  - automation
depends_on:
  - $root/ai-orchestration/manifests/process.manifest.yaml
  - $root/ai-orchestration/manifests/stage.manifest.yaml
  - $root/ai-orchestration/manifests/execution-role.manifest.yaml
related:
  - $root/AGENTS.md
  - $root/ai-orchestration/governance/quality-gates.md
last_updated: 2026-07-06
---

# Stage Definitions

This folder contains machine-readable stage definitions used by [Stage Manifest](../manifests/stage.manifest.yaml).

Stage YAML files are canonical for orchestration steps, gates, and transitions. Each stage contains steps, each step names one primary role via `role`, and role competencies resolve through [Execution Role Manifest](../manifests/execution-role.manifest.yaml). A step may also list an optional `supporting_roles` array naming additional reviewer perspectives that do not own the step's output — for example, `db_administrator` on schema/persistence-heavy steps. Playbooks remain supporting guidance for judgment, examples, and review prompts.

Processes choose which stages run for a target. Stages define how each stage runs. Do not put process selection rules inside stage files.

## Files

| Stage                 | File                               | Playbook                                                       | Purpose                                           |
| --------------------- | ---------------------------------- | -------------------------------------------------------------- | ------------------------------------------------- |
| Planning              | `planning.stage.yaml`              | [Planning](../playbooks/planning.md)                           | requirements and PRD-style scope                  |
| Design                | `design.stage.yaml`                | [Design](../playbooks/design.md)                               | architecture, NFRs, contracts, diagrams, security |
| Implementation        | `implementation.stage.yaml`        | [Implementation](../playbooks/implementation.md)               | implementation execution                          |
| Verification          | `verification.stage.yaml`          | [Verification](../playbooks/verification.md)                   | tests, smokes, scans, evidence                    |
| Acceptance            | `acceptance.stage.yaml`            | [Acceptance](../playbooks/acceptance.md)                       | final go/no-go decision                           |
| Debugging             | `debugging.stage.yaml`             | [Debugging](../playbooks/debugging.md)                         | reproduce, isolate, fix, verify                   |
| Documentation         | `documentation.stage.yaml`         | [Documentation](../playbooks/documentation.md)                 | canonical docs, links, manifests, vectors         |
| Knowledge Maintenance | `knowledge-maintenance.stage.yaml` | [Knowledge Maintenance](../playbooks/knowledge-maintenance.md) | drift repair and generated context maintenance    |

## Rules

### Stage Manifest Stages Steps Role Competencies

- Use stage and step IDs for transitions.
- Do not use prose next-step values.
- Use `continue_without_answer: false` for blockers and material unknowns.
- Keep explanation in playbooks and governance documents.
