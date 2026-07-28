---
name: delivery-governance
description: Use for the state contract of a delivery target — the README `## Status` block format, the `.delivery-status.yaml` sidecar convention, and the run journal. Trigger whenever a stage/step/role/result is read from or written to a target, or whenever a transition is about to be recorded.
---

# Delivery Governance

Use this guidance whenever you need to read or change a delivery target's state: its current position in a process, its result, its blocking questions, and the history of how it got there. A "target" is a directory (a capability folder, a feature folder) whose `README.md` carries a `## Status` block (or, under the exception below, a `.delivery-status.yaml` sidecar).

## When To Load

Load this for:

- Reading a target's current stage/step/role/result before doing any delivery work.
- Resuming a run after any gap or `/compact` — re-read the target's state and the run's own journal (`.agent/runs/`) before dispatching or re-dispatching anything; treat an already-recorded `pass`/`pass_with_risks` as complete rather than repeating it.
- Recording the result of an action or checkpoint (pass, pass_with_risks, blocked, failure) and deciding where that routes next.
- Any question about how state is written, who owns it, or what "authoritative" means here.

## Questions To Challenge

- Does the recorded state actually match the artifacts on disk — or is the block describing work that never left a session transcript?
- Is every blocking question either answered or still genuinely open — never silently dropped?
- Was the state record updated in the same change set as the evidence it describes?

## Common Failure Modes

- Advancing without evidence, or with unanswered blocking questions.
- Updating the evidence but not the state record (or the reverse) — the two belong to the same change set, always.
- Treating a self-reported result as the gate outcome without the checkpoint's own evidence verification.

## Evidence Verification at checkpoints

The independent-check practice for scored gates lives in the **`evidence-verification`** skill, loaded in-session by the orchestrating delivery-lead at every checkpoint: a mechanical outputs-exist check, then a factual read of whether the evidence satisfies the accepted acceptance criteria. Independence comes from the genuinely distinct reviewer roles already in the flow (the code reviewer is not the implementer; the security reviewer implemented nothing; QA judges evidence it did not produce) — not from a separately dispatched re-scorer. This superseded the earlier Blind Re-Score practice on 2026-07-23 (see `CHANGELOG.md`); do not reintroduce a blind re-scoring dispatch alongside it.

## Validation Evidence

- The README `## Status` block (or sidecar) matches the exact contract below.
- Every checkpoint decision for an active run has a corresponding line in that run's journal under the workspace run-log directory (`.agent/runs/`).
- The state record and the evidence it describes were updated in the same change set.

## The State Contract

**The README `## Status` block.** The block starts at the `## Status` heading and ends just before the next `##` heading. It contains exactly six bold-labeled bullets, in this order:

    ## Status

    - **Stage:** design
    - **Step:** finalize_promoted_knowledge
    - **Role:** solution_architect
    - **Result:** pass
    - **Blocking Questions:** []
    - **Last Updated:** 2026-07-14

    `pass`: this `discovery` run is finalized. [optional free prose paragraph explaining the result]

`Blocking Questions` is a YAML-style inline list: `[]` when empty, or `["question text", ...]` when not. After the six bullets, an optional free prose paragraph may explain the current result; when present it is preserved verbatim across writes that don't touch it. In the flattened action model, `Step` records the current action or checkpoint id and `Role` the persona that performed it.

**Authority.** State records are hand-maintained: update the README block (and `process-state.yaml`, where one exists from earlier tooling) together, in the same change set as the evidence the update describes, following the exact format above. The retired conductor (`tooling/orchestrate/`, removed 2026-07-23) used to write these mechanically; its append-only journal convention survives as the per-run journal the delivery-lead appends to under `.agent/runs/`.

**The `product-knowledge/capabilities/` exception.** `product-knowledge/CLAUDE.md` declares that repository independent of any cross-repo orchestration, process, stage, or execution-role vocabulary — it describes only its own product content. A README `## Status` block using words like `Stage`, `Step`, and `Role` is itself orchestration vocabulary, so for any target under `product-knowledge/capabilities/`, the six fields described above (`stage`, `step`, `role`, `result`, `blocking_questions`, `last_updated`, plus the optional free prose, spelled `notes`) live in a sidecar file named `.delivery-status.yaml`, sitting next to that target's `README.md`, using lowercase `snake_case` keys instead of the bold-labeled bullets — never inline in the README's canonical prose. `product-knowledge/capabilities/accounting/.delivery-status.yaml` is the reference example. Targets outside `product-knowledge/` keep the inline `## Status` block convention unchanged.
