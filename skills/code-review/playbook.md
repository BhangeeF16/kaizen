---
id: GUIDE-PLAYBOOK-CODE-REVIEW
title: "[GUIDE] Code Review Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - code-review
  - quality
depends_on:
  - $root/skills/code-review/stage.yaml
related:
  - $root/skills/_shared/competencies/backend.md
  - $root/skills/_shared/competencies/frontend.md
  - $root/skills/_shared/competencies/testing.md
  - $root/skills/_shared/competencies/security.md
last_updated: 2026-07-16
---

# Code Review Playbook

## Purpose

Use this playbook when the current stage is `code_review`.

## The What

Code review reviews an implementation diff — after implementation, before verification — for correctness, reuse/simplification/efficiency, adherence to this project's own conventions, and security-sensitive patterns. It is not a second implementation stage and not a substitute for verification's behavioral proof.

## The Where

Code-review evidence belongs in the active implementation plan or a review notes section.

## The How

Load `code-review.stage.yaml`. Review the diff against the implementation plan it claims to satisfy, not against an idealized rewrite. Flag findings with a concrete failure scenario, not a stylistic preference. Route anything with security impact to the Security Reviewer rather than adjudicating it as a correctness finding.

## Inputs

- Implementation diff (or changed files) for the active slice.
- `implementation-plan.md` for the slice.
- This project's coding standard (`Source Code - BE/AGENTS.md` for backend, or the frontend equivalent once Milestone 10 starts).

## Outputs

- Findings list, or an explicit no-findings record.
- Simplification/reuse/efficiency notes where applicable.
- Security-sensitive findings from the Security Reviewer, or an explicit no-findings record, when the diff is security-sensitive.
- Confirmation that findings were addressed, or explicitly deferred with a named owner.

## Not Todo List

- Do not re-litigate design decisions already accepted in `design.md` — escalate instead of overriding.
- Do not report style-only nits as blocking findings.
- Do not perform a security architecture review yourself — defer to the Security Reviewer.
- Do not advance to verification with unresolved, unacknowledged findings.

## Related Stage

- [Code Review Stage](../skills/code-review/stage.yaml)

## Related Documents

- [Backend Competency](../skills/_shared/competencies/backend.md)
- [Frontend Competency](../skills/_shared/competencies/frontend.md)
- [Testing Competency](../skills/_shared/competencies/testing.md)
- [Security Competency](../skills/_shared/competencies/security.md)
