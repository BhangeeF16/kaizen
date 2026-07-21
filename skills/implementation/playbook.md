---
id: GUIDE-PLAYBOOK-IMPLEMENTATION
title: "[GUIDE] Implementation Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - implementation
  - delivery
depends_on:
  - $root/skills/implementation/stage.yaml
related:
  - $root/manifests/process.manifest.yaml
  - $root/manifests/execution-role.manifest.yaml
  - $root/skills/_shared/competencies/backend.md
  - $root/skills/_shared/competencies/frontend.md
  - $root/skills/_shared/competencies/testing.md
last_updated: 2026-07-16
---

# Implementation Playbook

## Purpose

Use this playbook when the current stage is `implementation`.

## The What

Implementation executes an approved design and implementation plan without expanding product scope.

## The Where

Work happens in source code, feature documents, tests, and implementation evidence sections.

## The How

Load `implementation.stage.yaml`, execute only the active step, update evidence as work completes, and stop when missing inputs require user confirmation.

When a process run is active, update the target README's `## Status` block along with the related SDLC artifact.

## Inputs

- Approved planning and design outputs.
- Implementation plan.
- Relevant source-code context.

## Outputs

- Code or documentation changes.
- Tests or validation scripts.
- Evidence in the implementation plan.

## Not Todo List

- Do not start adjacent features.
- Do not skip verification because the build passes.
- Do not move to the next step while material questions are unanswered.
- Do not overwrite user changes.

## Related Stage

- [Implementation Stage](../skills/implementation/stage.yaml)

## Related Documents

- [Quality Gates](../skills/governance/quality-gates.md)
- [Documentation Standard](../skills/documentation-standards/documentation-standard.md)
