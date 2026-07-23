---
name: record-outcome
description: "Use when a delivery run's final decision has been issued and the outcome must be durably recorded: updating the target's feature status and linking the evidence that backs the decision. This is the record_outcome action of the acceptance stretch — one Agent-tool dispatch with subagent_type documentation-steward — the run's terminal recording step, which per the stage routing runs after knowledge maintenance completes, distinct from record-maintenance-evidence (which records the maintenance pass's own evidence)."
---

# Record Outcome

Record the run's outcome where the next reader will look for it. A decision that lives only in a session transcript was never really issued.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: documentation-steward`.

## Required inputs

- The final decision (accepted, blocked, or returned) with its outstanding questions.

## Required outputs (all mandatory)

- The target's feature status updated to reflect the decision — in the same change set as the related evidence, per the delivery-state contract.
- Evidence links — the decision's backing evidence linked from the status record, not restated.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
