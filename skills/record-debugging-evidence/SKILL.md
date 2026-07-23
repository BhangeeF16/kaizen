---
name: record-debugging-evidence
description: "Use when a fix has been verified and the debugging trail must be durably recorded: reproduction evidence, demonstrated root cause, the minimal fix, and the passing regression validation filed into the active plan or verification evidence. This is the record_debugging_evidence action of the debugging stretch — one Agent-tool dispatch with subagent_type documentation-steward — what makes the fix auditable later, distinct from record-outcome (the run's final acceptance record)."
---

# Record Debugging Evidence

File the debugging trail where the next investigator will find it. A fix whose reasoning lives only in a session transcript will be re-derived from scratch the next time the area breaks.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: documentation-steward`.

## Required inputs

- The fix validation evidence — reproduction, root cause, minimal fix, regression validation.

## Required outputs (all mandatory)

- Updated plan or verification evidence — the debugging trail recorded in the active implementation plan, validation audit, or issue notes, linked rather than restated where the artifacts already live elsewhere.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
