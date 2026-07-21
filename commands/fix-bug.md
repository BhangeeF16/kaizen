---
description: Reproduce or inspect a defect, isolate root cause, fix, verify, and record the knowledge update, as sequenced Agent-tool stage dispatches. Not for a brand-new feature (use /develop) or a single-stage request ("just debug this" — invoke ai-orchestration:debugging directly).
argument-hint: [bug description or target]
---

# Fix Bug

The Bug Fix process reproduces or inspects a real failure, isolates and fixes its root cause, verifies the fix, accepts it, and records the knowledge update — never jumping straight to a code change on a guessed cause.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/fix-bug.process.yaml` every time this command runs. Dispatch mechanics, the structured reporting contract, and advancement rules are shared across every process-orchestrator command in this plugin — defined once in `skills/_shared/orchestrator-conduct.md`, injected below. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/fix-bug.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/fix-bug` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one bug artifact this run is about. This process's own first stop condition is *bug artifact does not resolve to a canonical source* — if the request names no specific failure, or could plausibly mean more than one, stop and ask rather than guessing. Load **`ai-orchestration:delivery-governance`** and read the target's current state. Resume at the correct stage if state already exists; otherwise start at this process's own `entry` (stage `debugging`, step `reproduce_failure`).

## Stop conditions, applied concretely

- *Bug artifact does not resolve to a canonical source* — checked once, before the first dispatch.
- *Failure cannot be reproduced or inspected* — if `debugging`'s own report cannot demonstrate the failure at all, stop rather than let `implementation` guess at a fix for something never actually observed.
- *Root cause is speculative* — a `debugging` report whose root cause is an untested hypothesis, not a demonstrated one, does not clear this process's own bar even if the stage itself self-reports `pass`.
- *Fix changes scope beyond the defect* — if `implementation`'s or `code_review`'s report shows changes unrelated to the actual defect, stop and ask whether that expanded scope is genuinely intended.

**Blind Re-Score applies after every one of this process's 6 stages, not selectively.** Confirmed directly: `skills/debugging/stage.yaml`, `implementation/stage.yaml`, `code-review/stage.yaml`, `verification/stage.yaml`, `acceptance/stage.yaml`, and `knowledge-maintenance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check each stage's `Blind Re-Score` field per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied item by item: reproduction or inspected-failure evidence recorded, fix evidence recorded, regression validation recorded, and acceptance result recorded. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for judging whether a self-reported root cause is actually demonstrated versus merely plausible, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the Blind Re-Score practice.

## Instructions

1. Resolve the bug target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence per the shared Dispatch mechanics above, requiring the Structured stage result block back.
3. Apply the shared Deciding whether to advance rules, including the Blind Re-Score check, after every dispatch.
4. Stop immediately on `blocked` or `failure` — surface exactly what is blocking; do not dispatch the next stage "just to see."
5. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this command after `commands/fix-bug.process.yaml` changed, trust what you just read above over memory of a previous run.
