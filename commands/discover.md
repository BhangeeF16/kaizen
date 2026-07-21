---
description: Gather or refine requirements, and optionally a technical design, WITHOUT entering implementation — "scope this out", "what would it take to build X". Not for once implementation is meant to actually happen (use /develop instead).
argument-hint: [target to scope out]
---

# Discover

Discovery gathers or refines requirements, and optionally a technical design, without crossing into implementation. It is the one process command in this plugin whose own stage list can legitimately end after one stage — `design` is conditional, not mandatory, unlike every other process's fixed sequence.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/discover.process.yaml` every time this command runs. Dispatch mechanics, the structured reporting contract, and advancement rules are shared across every process-orchestrator command in this plugin — defined once in `skills/_shared/orchestrator-conduct.md`, injected below. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/discover.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/discover` invocation is the routing mechanism.

## Resolving the target and whether design is in scope

Before dispatching anything: resolve exactly one target (this process's own stop conditions include *target does not resolve uniquely*, *business outcome is unclear*, and *target ownership is unclear* — any is a reason to stop and ask, not guess). Load **`ai-orchestration:delivery-governance`** and read the target's current state.

**This is the one place this command genuinely departs from the shared Dispatch mechanics: do not assume `design` runs just because it's listed in the process definition above.** This process's own `completion.requires` says design evidence is recorded "when design was in scope," meaning scope is a real decision, not a formality. After `planning` reports its result, decide explicitly (and say so in your running summary) whether the request actually calls for a design pass too, or whether requirements alone answer what was asked. If genuinely unsure, this is exactly the kind of judgment call the `reasoning` meta-skill's Materiality Triggers exist for — don't silently default to either skipping design or always running it. Only dispatch `design` if this decision says to; every other part of the shared Dispatch mechanics (composing the prompt, reading the report skeptically, requiring the Structured stage result block, noting this is a discovery-only run so the dispatched stage should not assume implementation follows immediately) applies unchanged to whichever stage(s) actually run.

## Stop conditions, applied concretely

- *Target does not resolve uniquely* — checked once, before the first dispatch.
- *Business outcome is unclear* — if `planning`'s own report cannot state what the request is actually trying to achieve, stop rather than let a design pass elaborate an unclear goal.
- *Target ownership is unclear* — if it's not clear who owns the decision to accept this discovery's findings, stop and ask rather than assume.
- *User approval is required for scope decomposition* — if the target turns out to be larger than one discovery pass can meaningfully cover, stop and ask how to split it rather than silently narrowing scope.

**Blind Re-Score applies to whichever of this process's stages actually run.** `skills/plan/stage.yaml` and `skills/design/stage.yaml` both define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check the `Blind Re-Score` field on each dispatched stage's report per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report the run `completed` until this process's own `completion.requires` is satisfied: planning evidence recorded; design evidence recorded, but only when design was genuinely in scope; open questions recorded, explicitly, even if the list is empty. Produce a final summary: which stages actually ran and why, each one's result and evidence, every residual risk still open, and explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for the in-scope-or-not judgment call on `design`, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the Blind Re-Score practice.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch `planning`; after its report, explicitly decide (and record) whether `design` is in scope.
3. Dispatch `design` only if it is, applying the shared Deciding whether to advance rules including the Blind Re-Score check after each dispatch.
4. Stop immediately on `blocked` or `failure`.
5. Verify `completion.requires` item by item — accounting for whether `design` actually ran — before reporting the run `completed`.
6. If you are re-reading this command after `commands/discover.process.yaml` changed, trust what you just read above over memory of a previous run.
