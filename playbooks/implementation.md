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
  - $root/ai-orchestration/stages/implementation.stage.yaml
related:
  - $root/ai-orchestration/manifests/process.manifest.yaml
  - $root/ai-orchestration/manifests/execution-role.manifest.yaml
  - $root/ai-orchestration/competencies/backend.md
  - $root/ai-orchestration/competencies/frontend.md
  - $root/ai-orchestration/competencies/testing.md
last_updated: 2026-07-06
---

# Implementation Playbook

## Purpose

Use this playbook when the current stage is `implementation`.

## The What

Implementation executes an approved design and implementation plan without expanding product scope.

## The Where

Work happens in source code, feature documents, stage-state files, tests, and implementation evidence sections.

## The Who

Primary role: Team Lead. Supporting roles: Backend Developer, Frontend Developer, Security Reviewer, QA Engineer, DevOps Engineer, Documentation Steward.

## The How

Load `implementation.stage.yaml`, execute only the active step, update evidence as work completes, and stop when missing inputs require user confirmation.

When a process run is active, update the target README's `## Status` block along with the related SDLC artifact.

## Inputs

- Approved planning and design outputs.
- Implementation plan.
- Current stage state.
- Relevant source-code context.

## Outputs

- Code or documentation changes.
- Tests or validation scripts.
- Evidence in the implementation plan.
- Updated stage state.

## Todo List

- Read the plan before changing files.
- Keep changes scoped to the active step.
- Add or update tests with each behavioral change.
- Update affected canonical docs.
- Capture command output or validation evidence.

## Not Todo List

- Do not start adjacent features.
- Do not skip verification because the build passes.
- Do not move to the next step while material questions are unanswered.
- Do not overwrite user changes.

## Evidence Required

- Changed files match the approved scope.
- Tests or validation commands prove the change.
- Documentation drift is corrected.
- Stage state reflects the current step and score.

## Stop Conditions

- The implementation plan is ambiguous.
- Existing user changes conflict with the step.
- Required dependency or external service is unavailable.
- The current step cannot reach the minimum stage score.

## Related Stage

- [Implementation Stage](../stages/implementation.stage.yaml)

## Related Documents

- [Source Code Context](../../product-knowledge/references/source-code-context.md)
- [Quality Gates](../governance/quality-gates.md)
- [Documentation Standard](../standards/documentation-standard.md)
