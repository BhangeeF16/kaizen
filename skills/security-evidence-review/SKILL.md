---
name: security-evidence-review
description: "Use when a verified slice's security evidence must be independently judged: authorization and tenant validation evidence reviewed for completeness — including proof of what happens when a check is violated, not only when it succeeds — and residual security risks stated. This is the security_evidence_review action of the verification stretch — one Agent-tool dispatch with subagent_type security-reviewer — the evidence judge, distinct from security-review (which produced the evidence) and security-pattern-review (which judged the diff)."
---

# Security Evidence Review

Judge the security evidence, demanding the negative case. Proof the right user is allowed means nothing without proof the wrong user is denied.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: security-reviewer`. The dispatch prompt must explicitly instruct the subagent not to expand scope beyond proving the existing work.

## Required inputs

- The security-sensitive changes and their recorded evidence.

## Required outputs (all mandatory)

- Authorization or tenant validation evidence, judged complete or found wanting — with negative validation required: for security-sensitive behavior, evidence of what happens when the check is violated (wrong user, wrong tenant, missing permission, invalid input), not only when it succeeds.
- Residual security risks — explicit, even when the list is empty.

## Rules

- Missing negative-case evidence for a security-sensitive surface is itself a finding, not an acceptable gap.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
