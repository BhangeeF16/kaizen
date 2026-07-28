---
name: delivery-governance
description: Use for the state contract of a delivery run — the `.kaizen/runs/<run-id>/run.yaml` six-field state file, its append-only `journal.md`, and the run-workspace subfolder layout. Trigger whenever a stage/step/role/result is read from or written to a run, or whenever a transition is about to be recorded.
---

# Delivery Governance

Use this guidance whenever you need to read or change a delivery run's state: its current position in a process, its result, its blocking questions, and the history of how it got there. A "run" is one `.kaizen/runs/<run-id>/` workspace, scaffolded and advanced only through `kaizen.py run init`/`advance` (`bin/kaizen_run.py`) — never hand-edited.

## When To Load

Load this for:

- Reading a run's current stage/step/role/result before doing any delivery work.
- Resuming a run after any gap or `/compact` — re-read `run.yaml` and the run's own `journal.md` under `.kaizen/runs/<run-id>/` before dispatching or re-dispatching anything; treat an already-recorded `pass`/`pass_with_risks` as complete rather than repeating it.
- Recording the result of an action or checkpoint (pass, pass_with_risks, blocked, failure) and deciding where that routes next.
- Any question about how state is written, who owns it, or what "authoritative" means here.

## Questions To Challenge

- Does the recorded state actually match the artifacts on disk — or is `run.yaml` describing work that never left a session transcript?
- Is every blocking question either answered or still genuinely open — never silently dropped?
- Was `run.yaml` updated in the same change set as the evidence it describes?

## Common Failure Modes

- Advancing without evidence, or with unanswered blocking questions.
- Updating the evidence but not the state record (or the reverse) — the two belong to the same change set, always.
- Treating a self-reported result as the gate outcome without the checkpoint's own evidence verification.

## Evidence Verification at checkpoints

The independent-check practice for scored gates lives in the **`evidence-verification`** skill, loaded in-session by the orchestrating delivery-lead at every checkpoint: a mechanical outputs-exist check, then a factual read of whether the evidence satisfies the accepted acceptance criteria. Independence comes from the genuinely distinct reviewer roles already in the flow (the code reviewer is not the implementer; the security reviewer implemented nothing; QA judges evidence it did not produce) — not from a separately dispatched re-scorer. This superseded the earlier Blind Re-Score practice on 2026-07-23 (see `CHANGELOG.md`); do not reintroduce a blind re-scoring dispatch alongside it.

## Validation Evidence

- `run.yaml` matches the exact six-field contract below.
- Every checkpoint decision for an active run has a corresponding line in that run's own `journal.md`.
- `run.yaml` and the evidence it describes were updated in the same change set — via `kaizen.py run advance`, never a hand edit.

## The State Contract

**`run.yaml`.** Every run carries a `run.yaml` at the root of its `.kaizen/runs/<run-id>/` workspace, written only by `kaizen.py run advance` (`bin/kaizen_run.py`), with exactly six fields:

    stage: design
    step: finalize_promoted_knowledge
    role: solution_architect
    result: pass
    blocking_questions: []
    last_updated: 2026-07-14

`blocking_questions` is a YAML list: `[]` when empty, or `["question text", ...]` when not. In the flattened action model, `step` records the current action or checkpoint id and `role` the persona that performed it.

**`journal.md`.** Append-only, one line per transition, written by the same `kaizen.py run advance` call that updates `run.yaml`:

    - 2026-07-14T09:12:03Z stage=design step=finalize_promoted_knowledge role=solution_architect result=pass blocking=none

Never edit or delete a past line — a correction is a new appended line, not a rewrite. This is what a resume-after-`/compact` reads to reconstruct what already happened in a run before dispatching or re-dispatching anything.

**Authority.** `run.yaml` and `journal.md` are written only through `kaizen.py run init`/`advance` — never hand-edited. Writing either outside the CLI risks the two falling out of sync, which the "same change set" rule above exists to prevent. `kaizen.py run link-nodes` additionally merges created/updated graph node ids into the run's own `discovery/manifest.yaml` (see `write-document`) — also CLI-only, for the same reason.

**The run-workspace layout.** `kaizen.py run init` scaffolds these fixed subfolders under every `.kaizen/runs/<run-id>/`, one per delivery stage:

- `discovery/` — requirements-gathering notes (`notes.md`) and `manifest.yaml` (the graph node ids this run created/updated).
- `planning/` — the ExecPlan or implementation plan for this run, per `exec-plans-standard`.
- `design/` (with `design/diagrams/`) — technical design output, ADR drafts, diagrams.
- `implementation/` (with `implementation/evidence/`) — the diff and its supporting evidence.
- `verification/` (with `verification/evidence/`) — QA/test evidence.
- `acceptance/` (with `acceptance/evidence/`) — the acceptance decision and its evidence.

A stage's own evidence lives under its named folder; nothing here duplicates a graph node (`graph/nodes/`) — a run workspace is scratch state for one delivery pass, the graph is the durable knowledge fact that pass produces.
