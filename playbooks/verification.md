---
id: GUIDE-PLAYBOOK-VERIFICATION
title: "[GUIDE] Verification Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - verification
  - testing
  - evidence
depends_on:
  - $root/ai-orchestration/stages/verification.stage.yaml
related:
  - $root/ai-orchestration/competencies/testing.md
  - $root/ai-orchestration/competencies/security.md
  - $root/ai-orchestration/governance/quality-gates.md
last_updated: 2026-07-03
---

# Verification Playbook

## Purpose

Use this playbook when the current stage is `verification`.

## The What

Verification proves behavior, failure paths, documentation validity, security checks, and acceptance-criteria coverage.

## The Where

Verification evidence belongs in the active implementation plan, stage-state file, validation audit, or feature evidence section.

## The Who

Primary role: QA Engineer. Supporting roles: Security Reviewer, DevOps Engineer, Backend Developer, Frontend Developer, Documentation Steward, Team Lead.

## The How

Load `verification.stage.yaml`, run the narrowest meaningful tests first, then broader regression checks. Treat failed evidence as a blocker, not as a note to ignore.

## Inputs

- Implementation output.
- Acceptance criteria.
- Test plan.
- Security and NFR checks.

## Outputs

- Test results.
- Smoke evidence.
- Metadata/link/manifest validation results.
- Failure analysis when checks fail.
- Stage-state update.

## Todo List

- Run targeted tests for changed behavior.
- Run required smoke scripts or command validation.
- Check security-relevant paths.
- Validate documentation links and metadata when docs changed.
- Record evidence in the owning plan or audit.

## Not Todo List

- Do not accept work based only on compilation.
- Do not skip negative or failure-path cases.
- Do not claim docs are valid without link and metadata checks.
- Do not advance if validation evidence is missing.

## Evidence Required

- Commands run and outcomes recorded.
- Failed checks are either fixed or explicitly blocked.
- Acceptance criteria are covered.
- Security and documentation checks are represented when relevant.

## Stop Conditions

- Test failures are unexplained.
- Smoke scripts fail.
- Security checks are missing for security-sensitive work.
- Documentation validation fails after a documentation change.

## Related Stage

- [Verification Stage](../stages/verification.stage.yaml)

## Related Documents

- [Testing Competency](../competencies/testing.md)
- [Security Competency](../competencies/security.md)
- [Quality Gates](../governance/quality-gates.md)
