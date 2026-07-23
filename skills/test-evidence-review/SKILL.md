---
name: test-evidence-review
description: "Use when an implemented, code-reviewed slice's test evidence must be proven rather than trusted: reviewing actual test results, edge cases, and failure-path evidence against the acceptance criteria. This is the test_evidence_review action of the verification stretch — one Agent-tool dispatch with subagent_type qa-engineer (db-administrator supporting for schema/query evidence) — proving work that already exists, never adding new scope to prove a point."
---

# Test Evidence Review

Prove the existing work behaves as claimed. An untested claim is not evidence, and a green build is not a behavioral proof.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: qa-engineer`, with `db-administrator` named as the supporting lens when the evidence covers schema or query behavior. The dispatch prompt must explicitly instruct the subagent not to expand scope beyond proving the existing work — this stretch's own purpose, not a generic reminder.

## Required inputs

- The implementation evidence.

## Required outputs (all mandatory)

- Test results — actually observed, with the commands run and their output.
- Edge cases — which were exercised, which were consciously not, and why.
- Failure-path evidence — denied, invalid, duplicate/replay, and unavailable cases for anything correctness- or security-sensitive.

## Rules

- A claim with no evidence entry behind it is not passing-shaped, regardless of the result field attached to it.
- A required test environment genuinely unavailable is recorded as not-run with the reason — never converted into an assumed pass.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
