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
  - $root/ai-orchestration/stages/code-review.stage.yaml
related:
  - $root/ai-orchestration/competencies/backend.md
  - $root/ai-orchestration/competencies/frontend.md
  - $root/ai-orchestration/competencies/testing.md
  - $root/ai-orchestration/competencies/security.md
last_updated: 2026-07-08
---

# Code Review Playbook

## Purpose

Use this playbook when the current stage is `code_review`.

## The What

Code review reviews an implementation diff — after implementation, before verification — for correctness, reuse/simplification/efficiency, adherence to this project's own conventions, and security-sensitive patterns. It is not a second implementation stage and not a substitute for verification's behavioral proof.

## The Where

Code-review evidence belongs in the active implementation plan, a review notes section, or the feature's stage-state file.

## The Who

Primary role: Code Reviewer. Supporting role: Security Reviewer, required whenever the diff touches authentication, authorization, tenant isolation, secrets, or external-provider integration. Final disposition: Team Lead.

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
- Stage-state update.

## Todo List

- Diff the changed files against the implementation plan they claim to satisfy.
- Check for correctness bugs, not just style.
- Check for reuse of existing abstractions and duplicated logic that should be consolidated.
- Flag scope creep — changes beyond the approved implementation slice.
- Route auth/tenant/secret/external-provider-touching changes to the Security Reviewer.
- Record findings with file/line and a concrete failure scenario.

## Not Todo List

- Do not re-litigate design decisions already accepted in `design.md` — escalate instead of overriding.
- Do not report style-only nits as blocking findings.
- Do not perform a security architecture review yourself — defer to the Security Reviewer.
- Do not advance to verification with unresolved, unacknowledged findings.

## Evidence Required

- Findings list (or explicit no-findings) tied to specific files/lines.
- Security-sensitive findings recorded when the diff touches a security-sensitive surface.
- Confirmation that each finding was fixed or explicitly deferred with an owner and reason.

## Stop Conditions

- The diff touches an auth/tenant/secret-handling surface and no Security Reviewer pass has occurred.
- The diff conflicts with the accepted design without an escalation being raised.
- The diff expands scope beyond the approved implementation plan.

## Related Stage

- [Code Review Stage](../stages/code-review.stage.yaml)

## Related Documents

- [Backend Competency](../competencies/backend.md)
- [Frontend Competency](../competencies/frontend.md)
- [Testing Competency](../competencies/testing.md)
- [Security Competency](../competencies/security.md)
