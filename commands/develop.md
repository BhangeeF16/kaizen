---
description: Run one feature target through the full SDLC (planning, design, implementation, code review, verification, acceptance, knowledge maintenance) as sequenced Agent-tool stage dispatches. Not for a single-stage request ("just review this diff") — invoke that stage's own skill directly instead.
argument-hint: [feature target or description]
---

# Develop

The Development process runs one feature target through the full SDLC, stage by stage, in the fixed order the process definition below declares. It never skips a stage, never advances past a stage on a self-report alone, and never guesses the answer to a blocking or material-unknown question on the requester's behalf.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/develop.process.yaml` every time this command runs. Dispatch mechanics, the structured reporting contract, and advancement rules are shared across every process-orchestrator command in this plugin — defined once in `skills/_shared/orchestrator-conduct.md`, injected below. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/develop.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` or re-implement a general verb-and-target routing engine — this command's own `description` above plus explicit `/develop` invocation is the routing mechanism. If invoked for a target type this process's own `applies_to` (above) does not list, or for a request its own description does not genuinely match, stop and say so rather than forcing an unrelated request through the development sequence.

## Resolving the target

Before dispatching anything: resolve exactly one feature target this run is about (matching this workspace's `XXA-feature-slug`-shaped naming convention, or whatever unambiguous identifier the requester actually gave you). If the request could plausibly mean more than one feature, or names no feature at all, stop and ask — this is this process's own first stop condition (`target feature does not resolve uniquely`), not a generic best practice.

Once the target is resolved, load **`ai-orchestration:delivery-governance`** and read the target's current state — its README `## Status` block, `.delivery-status.yaml`, or `process-state.yaml`. If no recorded state yet, dispatch begins at this process's own `entry` (stage `planning`, step `gather_requirements`). If state already exists, resume dispatch at that stage rather than restarting from `planning` or silently skipping ahead past a stage whose own state does not show a passing result.

## Stop conditions, applied concretely

- *Target feature does not resolve uniquely* — checked once, before the first dispatch.
- *Planning or design evidence is missing before implementation* — before dispatching `implementation`, confirm both `planning` and `design` reported `pass` or `pass_with_risks`.
- *Material unknown remains unanswered* — any stage report carrying a non-empty `Blocking Questions` list that was not itself resolved before that stage's own report was finalized.
- *Required manual approval is missing* — `design`'s `visual_design` step transitions to `stop_for_manual_approval` before `detailed_prototypes` may begin; if a stage's report shows it reached such a checkpoint, confirm the approval was actually obtained, not silently assumed.

**Blind Re-Score applies after every one of this process's 7 stages, not selectively.** Confirmed directly: `skills/plan/stage.yaml`, `design/stage.yaml`, `implementation/stage.yaml`, `code-review/stage.yaml`, `verification/stage.yaml`, `acceptance/stage.yaml`, and `knowledge-maintenance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check each stage's `Blind Re-Score` field per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own live-injected `completion.requires` is genuinely satisfied, checked item by item: an acceptance result is recorded, the target's `process-state.yaml` is updated if the conductor is installed and initialized against this target, and documentation validation evidence is recorded. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for deciding whether a dispatched stage's self-report is actually good enough to advance on, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract at every stage transition and the Blind Re-Score practice.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence per the shared Dispatch mechanics above, requiring the Structured stage result block back.
3. After each dispatch, apply the shared Deciding whether to advance rules, including the Blind Re-Score check.
4. Stop immediately on `blocked` or `failure`; retry a `failure` once only after human confirmation.
5. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this command after `commands/develop.process.yaml` changed, trust what you just read above over any memory of a previous run.
