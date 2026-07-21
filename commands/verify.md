---
description: Prove already-existing work behaves as claimed (tests, docs, manifest checks) and reach an acceptance decision, WITHOUT adding new scope. Not for building or fixing something new (use /develop or /fix-bug) — this proves work that already exists.
argument-hint: [verification target or claim]
---

# Verify

The Verification process proves already-existing work behaves as claimed — tests, failure paths, security evidence, documentation validity — reaches an accepted/blocked/returned decision, and records the resulting knowledge update. It never adds new scope to prove a point, and it never treats an untested claim as evidence.

A note on names: this command (`/verify`, the **process**) is not the same thing as `ai-orchestration:verification` (the **stage**) it dispatches as its first step. The process wraps the stage plus two more stages the stage skill alone does not cover.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/verify.process.yaml` every time this command runs. Dispatch mechanics, the structured reporting contract, and advancement rules are shared across every process-orchestrator command in this plugin — defined once in `skills/_shared/orchestrator-conduct.md`, injected below. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/verify.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/verify` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one verification target (this process's own stop condition — *verification target does not resolve uniquely* — applies here just as directly as it does at the start of any other process). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct stage if state already exists, otherwise start at this process's own `entry` (stage `verification`, step `test_evidence_review`).

Every dispatch prompt for this process must additionally, explicitly instruct the dispatched subagent not to expand scope beyond proving the existing work — this process's own purpose, not a generic reminder in the shared Dispatch mechanics.

## Stop conditions, applied concretely

- *Required evidence is missing* — a stage asserting a claim with no evidence entry to back it is not passing-shaped, regardless of its self-reported `Result`.
- *Verification target does not resolve uniquely* — checked once, before the first dispatch.
- *Security-sensitive behavior lacks negative validation* — if the target touches auth, tenant isolation, or another security-sensitive surface, confirm `verification`'s report includes evidence of what happens when the check is violated, not only when it succeeds, before accepting its result.

**Blind Re-Score applies after all three of this process's stages.** `skills/verification/stage.yaml`, `skills/acceptance/stage.yaml`, and `skills/knowledge-maintenance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check each stage's `Blind Re-Score` field per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied: verification evidence recorded; acceptance result recorded; residual risks recorded, explicitly, even if the list is empty. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for judging whether evidence genuinely supports a claimed result, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the Blind Re-Score practice.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence per the shared Dispatch mechanics above, requiring the Structured stage result block back, and explicitly instructing each dispatched subagent not to expand scope.
3. Apply the shared Deciding whether to advance rules, including the Blind Re-Score check, after every dispatch.
4. Stop immediately on `blocked` or `failure`.
5. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this command after `commands/verify.process.yaml` changed, trust what you just read above over memory of a previous run.
