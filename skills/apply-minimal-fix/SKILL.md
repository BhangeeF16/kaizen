---
name: apply-minimal-fix
description: "Use when a demonstrated root-cause hypothesis exists and the smallest correct fix must be applied: changing only what the isolated cause requires and naming the regression validation that will prove it. This is the apply_minimal_fix action of the debugging stretch — one Agent-tool dispatch with subagent_type backend-developer — bounded strictly by the minimal fix target the isolate_root_cause checkpoint defined: a fix that changes scope beyond the defect is a stop condition, not initiative."
---

# Apply Minimal Fix

Fix the isolated cause — nothing else. Do not rewrite a subsystem because a narrow failure is frustrating.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: backend-developer`. The dispatch prompt carries the root-cause hypothesis and the minimal fix target from the isolate_root_cause checkpoint verbatim.

## Required inputs

- The root-cause hypothesis and minimal fix target from the isolate_root_cause checkpoint.

## Required outputs (all mandatory)

- The minimal fix — a diff limited strictly to the isolated cause.
- The regression validation target — the specific test/command that verify_fix will run to prove the failure no longer recurs.

## Rules

- A fix that changes scope beyond the defect stops the run for an explicit decision — even when the extra change looks like an improvement.
- The fix addresses the demonstrated cause, not the symptom: suppressing the failure's visible effect without touching its cause does not satisfy this action.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
