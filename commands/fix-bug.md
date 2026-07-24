---
description: Reproduce or inspect a defect, isolate its demonstrated root cause, apply and verify the minimal fix, review, accept, and record what was learned — as individually dispatched worker actions orchestrated in-session by the delivery-lead persona. Not for a brand-new feature (use /develop) or a single-action request ("just reproduce this" — invoke that action's own skill directly).
argument-hint: [bug description or target]
---

# Fix Bug

The Bug Fix process runs one defect through reproduce → isolate → minimal fix → verify → review → accept → learn, as a flat sequence of worker-action dispatches under a single orchestrating voice: this session, wearing the delivery-lead persona injected below. It never jumps to a code change on a guessed cause — the root cause is isolated at an in-session checkpoint, one tested hypothesis at a time, before any fix is dispatched.

The exact action sequence, checkpoint positions, completion criteria, and stop conditions are read live from `commands/fix-bug.process.yaml`. The orchestrating persona is read live from `agents/delivery-lead.md`. This command's dispatch mechanics, Structured action result contract, journal duty, and checkpoint handling are identical to `/develop`'s — defined in that command's own text and in the `ai-orchestration:evidence-verification` skill loaded at every checkpoint — and are not restated here beyond what is bug-specific. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/fix-bug.process.yaml"`

## Delivery-lead persona (live) — this session's own conduct for the whole run

!`cat "${CLAUDE_PLUGIN_ROOT}/agents/delivery-lead.md"`

## Resolving the target

Before dispatching anything: resolve exactly one bug artifact this run is about — a specific observed failure with a canonical source. If the request names no specific failure, or could plausibly mean more than one, stop and ask. Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the recorded position if state exists, otherwise begin at `reproduce_failure`. Then open this run's journal under this workspace's run-log directory (`.agent/runs/`), appended live per the persona's Run Journal duty.

## Dispatch mechanics

Identical to `/develop`: one action at a time from the live-injected sequence (skipping only what an `applicability` line genuinely excuses, every skip recorded at the next checkpoint), each dispatched as one synchronous `Agent`-tool call with the sequence entry's `role` as `subagent_type` (honoring any `role_note` — `apply_minimal_fix`'s persona follows the demonstrated cause), the action's own skill named for the subagent to load with the action id and target passed as its arguments, the action's contract quoted verbatim from its own entry in this process definition, and the Structured action result block required back — a missing or malformed block, or a non-empty `Blocking Questions` list, is handled exactly as `/develop` defines.

## The isolate_root_cause checkpoint — this command's productive core

After `reproduce_failure` reports, load **`ai-orchestration:evidence-verification`** and perform `isolate_root_cause` in-session: read the failure evidence, form **one hypothesis at a time**, test it against the evidence, and only when the cause is demonstrated — not merely plausible — define the minimal fix target. A cause that cannot be demonstrated from the evidence is a stop condition (*root cause is speculative*), not a license to dispatch a plausible fix. The hypothesis and fix target are carried verbatim in `apply_minimal_fix`'s dispatch prompt.

## Stop conditions, applied concretely

- *Bug artifact does not resolve to a canonical source* — checked once, before the first dispatch.
- *Failure cannot be reproduced or inspected* — if `reproduce_failure` cannot demonstrate the failure at all, stop; nothing downstream may guess at a fix for something never observed.
- *Root cause is speculative* — enforced at the `isolate_root_cause` checkpoint, above.
- *Fix changes scope beyond the defect* — if `apply_minimal_fix`'s or `diff_review`'s report shows changes unrelated to the actual defect, stop and ask whether the expanded scope is genuinely intended.

## Completion

Do not report the run `completed` until the live-injected `completion.requires` is satisfied item by item — reproduction evidence, demonstrated root cause, scope-limited fix evidence, the original failure observed passing, the recorded outcome with the status record updated in the same change set, the retrospective's proposals decided by the human, and the run journal genuinely existing. Then produce the final summary: every action's result and evidence, every checkpoint decision, residual risks, the retrospective's proposals and decisions, and the explicit completion status.

## Meta-skill references

- **`ai-orchestration:evidence-verification`** — loaded at every checkpoint; owns the gate procedure, the debugging routing row, and the isolate_root_cause contract.
- **`ai-orchestration:delivery-governance`** — the state contract read at target resolution and updated at every transition.
- **`ai-orchestration:reasoning`** — for judging demonstrated versus merely plausible, and the self-critique pass before declaring the run complete.

## Instructions

1. Resolve the bug target, read its recorded state, and open the run journal before dispatching anything.
2. Dispatch `reproduce_failure`; then perform `isolate_root_cause` in-session per the checkpoint section above.
3. Dispatch each remaining action in the live-injected sequence; at each checkpoint, load `ai-orchestration:evidence-verification` in-session and journal the decision.
4. Enforce the four stop conditions above as hard rules — especially the speculative-root-cause bar and the defect-scope boundary.
5. After `record_maintenance_evidence`, dispatch `record_outcome`, then `process_retrospective`; put the retrospective's proposals to the human and record each decision.
6. Verify `completion.requires` item by item before reporting the run `completed`.
7. If you are re-reading this command after `commands/fix-bug.process.yaml` or `agents/delivery-lead.md` changed, trust what you just read above over memory of a previous run.
