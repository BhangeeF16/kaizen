---
name: delivery-governance
description: Use for the state contract of a delivery target — the README `## Status` block format, `process-state.yaml`, and the transition journal. Trigger whenever a stage/step/role/result is read from or written to a target, whenever a transition is about to be recorded, or whenever `orchestrate state`/`transition`/`init` is invoked or would be invoked if installed.
---

# Delivery Governance Competency

Use this competency whenever you need to read or change a delivery target's state: its current stage, step, role, and result, its blocking questions, and the history of how it got there. A "target" is a directory (a capability folder, a feature folder) whose `README.md` carries a `## Status` block.

## When To Load

Load this for:

- Reading a target's current stage/step/role/result before doing any stage work.
- Recording the result of a step (pass, pass_with_risks, blocked, failure, and so on) and deciding where that routes next.
- Investigating whether a target's two state records (the README block and `process-state.yaml`) agree.
- Any question about how state is written, who owns it, or what "authoritative" means here.

## Required Context

- The target's `README.md` — specifically its `## Status` section.
- The target's `process-state.yaml`, when the conductor (`ai-orchestration/tooling/orchestrate/`) has been installed and initialized against this target.
- The process and stage the target is running (`manifests/process.manifest.yaml`, `manifests/stage.manifest.yaml`, the relevant `processes/*.process.yaml` and `stages/*.stage.yaml`).

## Source Paths To Inspect

- `$root/manifests/process.manifest.yaml` — `state_rules.schema_owner` names the schema that defines the shape of `process-state.yaml` (the conductor's `process-state.schema.json` once installed).
- The target's own `README.md` and, when present, its `process-state.yaml`.
- `$root/tooling/orchestrate/` — the conductor package, when present on this machine.

## Questions To Challenge

- Is `process-state.yaml` authoritative here, or is this a conductor-less environment where the README block is the only record?
- Did the last change to either record go through `orchestrate transition`, or was it hand-edited?
- Do the two records actually agree — same stage, same step, same role, same result?
- Is every blocking question either answered or still genuinely open — never silently dropped?

## Common Failure Modes

- Hand-editing `process-state.yaml` or the README `## Status` block directly instead of running `orchestrate transition`.
- Advancing a stage/step without evidence, or with unanswered blocking questions.
- Letting the README block and `process-state.yaml` drift out of agreement.
- Treating a self-reported score as the gate result instead of the deterministic gate evaluation.

## Validation Evidence

- `orchestrate state check --target <path>` exits 0 (no drift).
- Every accepted transition has a corresponding line in the append-only journal (`<workspace>/.agent/runs/journal.jsonl`).
- The README `## Status` block matches the exact contract below.

## Related Stages

- Every stage: state is read at entry and written at every transition, regardless of which stage is running.

## The State Contract

**The README `## Status` block.** The block starts at the `## Status` heading and ends just before the next `##` heading. It contains exactly six bold-labeled bullets, in this order:

    ## Status

    - **Stage:** design
    - **Step:** finalize_promoted_knowledge
    - **Role:** solution_architect
    - **Result:** pass
    - **Blocking Questions:** []
    - **Last Updated:** 2026-07-14

    `pass`: this `knowledge_update` run is finalized. [optional free prose paragraph explaining the result]

`Blocking Questions` is a YAML-style inline list: `[]` when empty, or `["question text", ...]` when not. After the six bullets, an optional free prose paragraph may explain the current result; when present it is preserved verbatim across writes that don't touch it.

**Authority.** Where the conductor (`ai-orchestration/tooling/orchestrate/`) is installed and initialized against a target, `process-state.yaml` is the authoritative record and the README `## Status` block is a *generated projection* the conductor renders from it — kept so humans and conductor-less sessions can read state in place, but never hand-edited. Every transition is appended to the journal. Because one command writes both records from the same data, the two records cannot disagree; `orchestrate state check` exists as a tripwire against out-of-band edits, not as a routine drift-resolution step.

**Transitional rule.** Until the conductor is installed on a given machine or the target hasn't been initialized with it, update both the README block and `process-state.yaml` (when one exists) together, in the same change, by hand — following the exact format above.

**The `product-knowledge/capabilities/` exception.** `product-knowledge/CLAUDE.md` declares that repository independent of any cross-repo orchestration, process, stage, or execution-role vocabulary — it describes only its own product content. A README `## Status` block using words like `Stage`, `Step`, and `Role` is itself orchestration vocabulary, so for any target under `product-knowledge/capabilities/`, the six fields described above (`stage`, `step`, `role`, `result`, `blocking_questions`, `last_updated`, plus the optional free prose, spelled `notes`) live in a sidecar file named `.delivery-status.yaml`, sitting next to that target's `README.md`, using lowercase `snake_case` keys instead of the bold-labeled bullets — never inline in the README's canonical prose. `product-knowledge/capabilities/accounting/.delivery-status.yaml` is the reference example. Targets outside `product-knowledge/` keep today's inline `## Status` block convention unchanged.

This exception is documentation-only today: `tooling/orchestrate/src/orchestrate/checkpoint.py` (`read_state`/`write_state`) has no awareness of it and unconditionally reads and writes `target_dir / "README.md"`'s `## Status` block for whatever target directory it is pointed at. No `process-state.yaml` exists anywhere under `product-knowledge/` today (confirmed by search), so the conductor has never actually been initialized against a `product-knowledge/capabilities/` target and nothing is silently broken yet — but running `orchestrate init`, `transition`, or `run-step` against one would recreate an inline `## Status` block in that target's README, undoing this exception. Do not run those commands against a `product-knowledge/capabilities/` target until `checkpoint.py` is taught this exception (or the conductor is retired in favor of native hooks, which `2026-07-18-ai-orchestration-plugin-conversion.md`'s later milestones already plan to do) — whoever does either should carry this sidecar rule forward.
