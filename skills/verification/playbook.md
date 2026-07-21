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
  - $root/skills/verification/stage.yaml
related:
  - $root/skills/_shared/competencies/testing.md
  - $root/skills/_shared/competencies/security.md
  - $root/skills/governance/quality-gates.md
last_updated: 2026-07-16
---

# Verification Playbook

## Purpose

Use this playbook when the current stage is `verification`.

## The What

Verification proves behavior, failure paths, documentation validity, security checks, and acceptance-criteria coverage.

## The Where

Verification evidence belongs in the active implementation plan, validation audit, or feature evidence section.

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

## Not Todo List

- Do not accept work based only on compilation.
- Do not skip negative or failure-path cases.
- Do not claim docs are valid without link and metadata checks.
- Do not advance if validation evidence is missing.

## Related Stage

- [Verification Stage](../skills/verification/stage.yaml)

## Related Documents

- [Testing Competency](../skills/_shared/competencies/testing.md)
- [Security Competency](../skills/_shared/competencies/security.md)
- [Quality Gates](../skills/governance/quality-gates.md)
