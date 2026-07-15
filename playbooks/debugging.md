---
id: GUIDE-PLAYBOOK-DEBUGGING
title: "[GUIDE] Debugging Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - debugging
  - troubleshooting
depends_on:
  - $root/ai-orchestration/stages/debugging.stage.yaml
related:
  - $root/ai-orchestration/competencies/backend.md
  - $root/ai-orchestration/competencies/testing.md
  - $root/ai-orchestration/competencies/operations.md
last_updated: 2026-07-03
---

# Debugging Playbook

## Purpose

Use this playbook when the current stage is `debugging`.

## The What

Debugging reproduces a failure, isolates the cause, applies the smallest correct fix, and verifies that the failure does not recur.

## The Where

Debugging evidence belongs in the active implementation plan, validation audit, issue notes, or feature stage-state file.

## The Who

Primary role: Team Lead or owning developer. Supporting roles: QA Engineer, DevOps Engineer, Security Reviewer when the defect touches auth, data exposure, or dependency risk.

## The How

Load `debugging.stage.yaml`, reproduce first, form one hypothesis at a time, test the hypothesis, then fix. Do not rewrite a subsystem because a narrow failure is frustrating.

## Inputs

- Failure output.
- Reproduction steps.
- Recent changes.
- Relevant logs, tests, or smoke output.

## Outputs

- Reproduction evidence.
- Root cause or narrowed cause.
- Minimal fix.
- Regression validation.
- Stage-state update.

## Todo List

- Reproduce the failure.
- Identify the smallest failing boundary.
- Inspect recent changes and dependencies.
- Add or update a regression test when practical.
- Record the fix and validation evidence.

## Not Todo List

- Do not guess without reproduction.
- Do not make broad rewrites as the first fix.
- Do not ignore flaky or intermittent failures.
- Do not advance until the same failure path is validated.

## Evidence Required

- Failure reproduced or explicitly classified as unreproducible with evidence.
- Cause narrowed enough to justify the fix.
- Validation proves the failure path is resolved.

## Stop Conditions

- The failure cannot be reproduced and no evidence is available.
- Fix requires changing product behavior.
- The next hypothesis requires external access or user input.
- Security impact is possible but not reviewed.

## Related Stage

- [Debugging Stage](../stages/debugging.stage.yaml)

## Related Documents

- [Testing Competency](../competencies/testing.md)
- [Operations Competency](../competencies/operations.md)
- [Quality Gates](../governance/quality-gates.md)
