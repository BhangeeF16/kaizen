---
id: COMPETENCY-CODE-REVIEW
title: "[COMPETENCY] Code Review"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - code-review
depends_on:
  - $root/AGENTS.md
related:
  - $root/README.md
last_updated: 2026-07-22
---

# Code Review Competency

Use this competency when reviewing implementation diffs for correctness, simplification, reuse, efficiency, and adherence to project coding conventions.

## When To Load

Load this for:

- Diff review after implementation and before verification.
- Correctness review against the implementation plan.
- Simplification and efficiency review.
- Project coding convention adherence.
- Flagging security-sensitive patterns for Security Reviewer judgment.

## Required Context

- Accepted design and implementation plan.
- Project coding standards and conventions.
- Approved feature acceptance criteria.
- Related capability architecture and existing patterns.

## Source Paths To Inspect

- Changed source files in the diff.
- Related existing patterns in the same capability.
- Test files written to support the change.
- Relevant documentation or comments explaining design decisions.

## Questions To Challenge

- Does the diff implement the approved plan, or does it introduce undeclared scope?
- For each finding, is there a concrete failure scenario (wrong output, crash, data corruption, security gap) or demonstrated duplication/inefficiency behind it — not just a style preference?
- Are there security-sensitive surfaces (auth, tenant, secret handling) that need Security Reviewer judgment instead?
- Does the diff conflict with accepted design, or is it within-plan variation?
- Are there opportunities for reuse, simplification, or efficiency gains with concrete justification?

## Code Review Output Rules

When acting as Code Reviewer, produce or validate a diff review against the implementation plan it claims to satisfy — not against an idealized rewrite you'd personally prefer.

The review should include:

- A findings list tied to specific files/lines, each tagged as must-fix or worth-noting.
- For must-fix findings: a concrete failure scenario or demonstrated inefficiency, not a style preference.
- For worth-noting findings: observations that improve clarity but are not blocking.
- Security-sensitive patterns explicitly flagged for Security Reviewer judgment.
- Scope-creep identification (changes beyond the approved slice) escalated as a design/planning decision, not resolved inline.
- Confirmation each finding was fixed or explicitly deferred with a named owner and reason.

## Stop Conditions

Stop and raise a required question rather than guessing when:

- The diff touches an auth, tenant, or secret-handling surface and no Security Reviewer pass has occurred.
- The diff conflicts with the accepted design and no escalation has been raised.
- The diff expands scope beyond the approved implementation plan.
- A finding's severity or category is unclear — stop and ask rather than adjudicate silently.

## Review Scope And Ownership

Code Review owns:

- Diff correctness against the implementation plan.
- Simplification, reuse, and efficiency cleanups with concrete justification.
- Adherence to project coding conventions.
- Flagging security-sensitive patterns for Security Reviewer escalation.

Code Review does NOT own:

- Architecture or design decisions (escalate to Solution Architect).
- Business rule interpretation (escalate to Business Analyst or domain owner).
- Final accept/reject authority (that belongs to Delivery Lead).
- Deep security-architecture judgment (flag it, don't adjudicate it).

## Common Failure Modes

- Reporting style-only nits as blocking findings.
- Guessing at security implications instead of flagging for Security Reviewer.
- Adjudicating design conflicts instead of escalating.
- Accepting scope creep without raising it as a planning issue.
- Blocking on personal preference instead of concrete failure scenario or efficiency gap.

## Validation Evidence

- A reviewed diff with a findings list tied to specific files/lines, or an explicit no-findings record.
- For each finding, either a fixed diff or explicit deferral with named owner and reason.
- Security-sensitive patterns identified and flagged.
- Scope boundaries confirmed against the approved implementation plan.

## Related Stages

- `implementation`
- `code_review`
- `verification`
- `acceptance`
