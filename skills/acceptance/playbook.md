---
id: GUIDE-PLAYBOOK-ACCEPTANCE
title: "[GUIDE] Acceptance Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - acceptance
  - audit
depends_on:
  - $root/skills/acceptance/stage.yaml
related:
  - $root/skills/governance/quality-gates.md
  - $root/AGENTS.md
last_updated: 2026-07-16
---

# Acceptance Playbook

## Purpose

Use this playbook when the current stage is `acceptance`.

## The What

Acceptance decides whether the work is complete, blocked, or returned to an earlier stage step.

## The Where

Acceptance conclusions belong in the active implementation plan, validation audit, feature state, or final response.

## The How

Load `acceptance.stage.yaml`, review evidence, separate facts from assumptions, and explicitly state residual risks before marking work complete.

## Inputs

- Verification evidence.
- Implementation plan evidence.
- User acceptance criteria.

## Outputs

- Acceptance result.
- Assumptions made.
- Edge cases and residual risks.
- Validation strategy or completed validation evidence.
- Required follow-up questions when blocked.

## Not Todo List

- Do not rubber-stamp work.
- Do not hide incomplete validation.
- Do not mark complete when required user input is missing.
- Do not advance on a score below the stage minimum.

## Related Stage

- [Acceptance Stage](../skills/acceptance/stage.yaml)

## Related Documents

- [Quality Gates](../skills/governance/quality-gates.md)
- [AI Contributor Guide](../skills/agent-conduct/ai-contributor-guide.md)
- [AGENTS](../../AGENTS.md)
