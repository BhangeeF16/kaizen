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
  - $root/skills/debugging/stage.yaml
related:
  - $root/skills/_shared/competencies/backend.md
  - $root/skills/_shared/competencies/testing.md
  - $root/skills/_shared/competencies/operations.md
last_updated: 2026-07-16
---

# Debugging Playbook

## Purpose

Use this playbook when the current stage is `debugging`.

## The What

Debugging reproduces a failure, isolates the cause, applies the smallest correct fix, and verifies that the failure does not recur.

## The Where

Debugging evidence belongs in the active implementation plan, validation audit, or issue notes.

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

## Not Todo List

- Do not guess without reproduction.
- Do not make broad rewrites as the first fix.
- Do not ignore flaky or intermittent failures.
- Do not advance until the same failure path is validated.

## Related Stage

- [Debugging Stage](../skills/debugging/stage.yaml)

## Related Documents

- [Testing Competency](../skills/_shared/competencies/testing.md)
- [Operations Competency](../skills/_shared/competencies/operations.md)
- [Quality Gates](../skills/governance/quality-gates.md)
