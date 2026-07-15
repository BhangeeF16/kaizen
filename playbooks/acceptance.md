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
  - $root/ai-orchestration/stages/acceptance.stage.yaml
related:
  - $root/ai-orchestration/governance/quality-gates.md
  - $root/AGENTS.md
last_updated: 2026-07-03
---

# Acceptance Playbook

## Purpose

Use this playbook when the current stage is `acceptance`.

## The What

Acceptance decides whether the work is complete, blocked, or returned to an earlier stage step.

## The Where

Acceptance conclusions belong in the active implementation plan, validation audit, feature state, or final response.

## The Who

Primary role: Team Lead. Supporting roles: QA Engineer, Security Reviewer, Documentation Steward, Product Owner when business tradeoffs remain.

## The How

Load `acceptance.stage.yaml`, review evidence, separate facts from assumptions, and explicitly state residual risks before marking work complete.

## Inputs

- Verification evidence.
- Implementation plan evidence.
- Stage state.
- User acceptance criteria.

## Outputs

- Acceptance result.
- Assumptions made.
- Edge cases and residual risks.
- Validation strategy or completed validation evidence.
- Required follow-up questions when blocked.

## Todo List

- Confirm scope was completed.
- Confirm validation evidence is enough.
- Audit assumptions and edge cases.
- Confirm docs and stage state are updated.
- Decide accepted, blocked, or return-to-step.

## Not Todo List

- Do not rubber-stamp work.
- Do not hide incomplete validation.
- Do not mark complete when required user input is missing.
- Do not advance on a score below the stage minimum.

## Evidence Required

- Scope checklist completed.
- Tests or validations recorded.
- Documentation updates completed when relevant.
- Risks and assumptions are visible.

## Stop Conditions

- Required evidence is missing.
- Residual risk changes the product or architecture decision.
- A required user question is unanswered.
- Stage score is below minimum.

## Related Stage

- [Acceptance Stage](../stages/acceptance.stage.yaml)

## Related Documents

- [Quality Gates](../governance/quality-gates.md)
- [AI Contributor Guide](../governance/ai-contributor-guide.md)
- [AGENTS](../../AGENTS.md)
