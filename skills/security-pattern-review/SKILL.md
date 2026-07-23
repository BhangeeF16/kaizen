---
name: security-pattern-review
description: "Use when a diff's security-sensitive changes need the dedicated security pattern pass during code review: auth, tenant, permission, and secret-handling patterns in the actual diff judged by the security lens, producing security findings or an explicit no-findings record. This is the security_pattern_review action of the code-review stretch — one Agent-tool dispatch with subagent_type security-reviewer — the reviewer of what diff-review flagged, distinct from security-review (implementation-stage evidence production)."
---

# Security Pattern Review

Judge the diff's security-sensitive patterns. Diff-review flags; this action adjudicates — with a role that implemented none of it.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: security-reviewer`.

## Required inputs

- The security-sensitive changes — the flagged portions of the diff, plus anything this pass's own scan of the diff adds.

## Required outputs (all mandatory)

- Security-sensitive findings — each tied to specific routes/files with a concrete exploit scenario — or an explicit no-findings record.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
