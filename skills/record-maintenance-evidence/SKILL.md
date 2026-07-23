---
name: record-maintenance-evidence
description: "Use when a run's knowledge-maintenance pass is complete and its evidence must be durably recorded: the maintenance validation output filed into the active plan or audit record so the maintenance claim is checkable later. This is the record_maintenance_evidence action of the knowledge-maintenance stretch — one Agent-tool dispatch with subagent_type documentation-steward — the evidence-filing step, distinct from record-outcome (which records the run's final acceptance decision)."
---

# Record Maintenance Evidence

File the maintenance pass's evidence where it can be audited. A maintenance pass whose evidence lives nowhere durable did not happen, as far as the next run can tell.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: documentation-steward`.

## Required inputs

- The maintenance validation output — drift report, repairs made, refresh output.

## Required outputs (all mandatory)

- The evidence recorded in the active plan or audit record — linked or embedded, with anything explicitly not done (and why) stated alongside what was.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
