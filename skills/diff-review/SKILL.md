---
name: diff-review
description: "Use when an implementation slice's full diff needs review for correctness, simplification, reuse, efficiency, and convention adherence before verification: findings tied to specific files/lines with concrete failure scenarios, or an explicit no-findings record. This is the diff_review action of the code-review stretch — one Agent-tool dispatch with subagent_type code-reviewer (db-administrator supporting for schema/query diffs) — distinct from security-pattern-review (the security half of code review, judged by a different role)."
---

# Diff Review

Review the diff against the plan it claims to satisfy. The implementer's own validation proved it runs; this action judges whether it is correct, minimal, and conventional.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: code-reviewer`, with `db-administrator` named in the prompt as the supporting lens when the diff contains schema, migration, or query changes.

## Required inputs

- The implementation diff.
- `implementation-plan.md`.

## Required outputs (all mandatory)

- Correctness findings — each tied to specific files/lines with a concrete failure scenario — or an explicit no-findings record.
- Simplification/reuse/efficiency notes, each with concrete justification, tagged must-fix or worth-noting.

## Rules

- Security-sensitive patterns in the diff are flagged for security-pattern-review, never adjudicated here.
- Scope creep found in the diff is escalated as a planning matter, not resolved inline.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
