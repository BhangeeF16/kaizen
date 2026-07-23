---
name: runtime-evidence-review
description: "Use when a verified slice's runtime evidence must be independently judged: the runtime validation output reviewed for whether it actually proves operational readiness, producing compose/operational evidence assessment and any runtime blockers. This is the runtime_evidence_review action of the verification stretch — one Agent-tool dispatch with subagent_type devops-ops — the judge of runtime-validation's earlier output, not a re-run of it."
---

# Runtime Evidence Review

Judge whether the recorded runtime evidence proves what it claims. "The smoke passed" is reviewed against what the smoke actually exercised.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: devops-ops`. The dispatch prompt must explicitly instruct the subagent not to expand scope beyond proving the existing work.

## Required inputs

- The runtime validation output.

## Required outputs (all mandatory)

- Compose or operational evidence assessment — did the recorded checks hit real endpoints and real behavior, or only container liveness.
- Runtime blockers — anything the evidence shows is not actually ready, stated as a blocker rather than a note.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
