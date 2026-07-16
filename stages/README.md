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
  - $root/manifests/process.manifest.yaml
  - $root/manifests/stage.manifest.yaml
  - $root/manifests/execution-role.manifest.yaml
related:
  - $root/AGENTS.md
  - $root/governance/quality-gates.md
last_updated: 2026-07-16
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

### Gate And Transition Shape

Each stage file declares its complete gate and transition rules exactly once, at the top level: `gate_defaults` (`minimum_score`, `preferred_score`, `blocking_unknown_action`) and `transition_defaults` (all ten keys named in [Stage Manifest](../manifests/stage.manifest.yaml)'s `required_transition_keys`). A step only declares its own `gate` or `transitions` key when it genuinely differs from the stage-level defaults — as a partial map naming just the differing keys (see `design.stage.yaml`'s `clarify_requirements`, `finalize_promoted_knowledge`, and `visual_design` steps for examples). A step with no `gate`/`transitions` key of its own simply inherits the stage-level defaults in full. Anything reading a step's effective gate or transitions (the conductor's `effective_step`, or a human reader) overlays the step's partial override, when present, on top of the stage-level defaults.
