---
id: GUIDE-PLAYBOOKS-README
title: "[GUIDE] Playbooks Index"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - playbooks
  - stages
  - planning
  - design
  - implementation
  - verification
  - acceptance
  - debugging
  - knowledge-maintenance
depends_on:
  - $root/ai-orchestration/manifests/stage.manifest.yaml
  - $root/ai-orchestration/stages/README.md
related:
  - $root/AGENTS.md
  - $root/ai-orchestration/manifests/execution-role.manifest.yaml
last_updated: 2026-07-03
---

# Playbooks

This directory contains stage-aligned guidance for AI agents and humans. Use [Stage Manifest](../manifests/stage.manifest.yaml) and [Stage Definitions](../stages/README.md) for machine-readable orchestration. Use these playbooks for judgment, examples, evidence expectations, stop conditions, and role nuance.

## Index

| Stage                 | Playbook                                          | Machine-Readable Stage                                                         |
| --------------------- | ------------------------------------------------- | ------------------------------------------------------------------------------ |
| Planning              | [Planning](planning.md)                           | [planning.stage.yaml](../stages/planning.stage.yaml)                           |
| Design                | [Design](design.md)                               | [design.stage.yaml](../stages/design.stage.yaml)                               |
| Implementation        | [Implementation](implementation.md)               | [implementation.stage.yaml](../stages/implementation.stage.yaml)               |
| Verification          | [Verification](verification.md)                   | [verification.stage.yaml](../stages/verification.stage.yaml)                   |
| Acceptance            | [Acceptance](acceptance.md)                       | [acceptance.stage.yaml](../stages/acceptance.stage.yaml)                       |
| Debugging             | [Debugging](debugging.md)                         | [debugging.stage.yaml](../stages/debugging.stage.yaml)                         |
| Documentation         | [Documentation](documentation.md)                 | [documentation.stage.yaml](../stages/documentation.stage.yaml)                 |
| Knowledge Maintenance | [Knowledge Maintenance](knowledge-maintenance.md) | [knowledge-maintenance.stage.yaml](../stages/knowledge-maintenance.stage.yaml) |

## Relationship To Stage YAML

Stage YAML is canonical for step order, gates, and transitions. Playbooks are canonical for execution nuance: the what, where, who, how, evidence requirements, and explicit stop conditions.

Do not add topic-named playbooks unless a new stage is first added to [Stage Manifest](../manifests/stage.manifest.yaml). If a stage needs more detail, update its playbook or move durable rules into standards, governance, competencies, architecture, or decisions and link to the canonical owner.

## Retrieval Hint

For queries such as planning requirements, technical design, implementation execution, verification evidence, acceptance audit, debugging, documentation updates, or knowledge maintenance, start with this index and then load the matching stage file.
