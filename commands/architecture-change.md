---
description: Run an architecture change or migration through a mandatory recorded ADR before technical design begins, then implementation through knowledge maintenance. Not for an ordinary feature with no system-wide decision at stake (use /develop instead).
argument-hint: [architecture change or migration]
---

# Architecture Change

The Architecture Change process runs an architecture change or migration through a mandatory recorded decision — an Architecture Decision Record — before technical design begins, then the same implementation-through-knowledge-maintenance sequence `/develop` uses. It never lets technical design start on an unapproved decision, and it never treats the ADR step as optional or skippable because the requester seems confident about the answer already.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/architecture-change.process.yaml` every time this command runs, including its own `step_scope` narrative explaining exactly where `adr_drafting` sits in the sequence relative to `planning` and `design`. Dispatch mechanics, the structured reporting contract, and advancement rules are shared across every process-orchestrator command in this plugin — defined once in `skills/_shared/orchestrator-conduct.md`, injected below. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/architecture-change.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/architecture-change` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one architecture change or cross-cutting concern this run is about (this process's own stop condition — *target capability or cross-cutting concern does not resolve uniquely* — is stricter than an ordinary feature's target resolution precisely because the blast radius here is bigger). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct stage if state already exists, otherwise start at this process's own `entry` (stage `planning`, step `gather_requirements`).

## The ADR-approval gate — this process's central departure from every dispatch that follows it

This is the one place this command overrides the shared Dispatch mechanics' generic "read the report skeptically" instruction with something stronger and non-negotiable: **`design`'s own `clarify_requirements`/`technical_design` steps must not begin until `adr_drafting`'s `adr_review` has flipped the drafted ADR's lifecycle status from `Design` to `Approved`.** Every dispatch prompt from `adr_drafting` onward must carry the ADR's own file path and its Approved status explicitly, so every later stage can point at the approved decision rather than re-deriving or re-arguing it. Before dispatching `design` specifically: independently confirm the ADR's lifecycle status is `Approved` by reading the file — do not proceed on `adr_drafting`'s self-report of `pass` alone. A self-report and a genuinely flipped lifecycle status are not automatically the same thing, and this is the one check in this process that most directly protects against the failure mode the whole ADR step exists to prevent.

## Stop conditions, applied concretely

- *Target capability or cross-cutting concern does not resolve uniquely* — checked once, before the first dispatch.
- *Technical_design begins before the ADR reaches Approved lifecycle status* — this process's own central guarantee, per the ADR-approval gate above.
- *Planning or design evidence is missing before implementation* — before dispatching `implementation`, confirm `planning`, `adr_drafting`, and `design` all reported `pass` or `pass_with_risks`.
- *Material unknown remains unanswered* — any stage report carrying a non-empty `Blocking Questions` list that wasn't resolved before that report was finalized.
- *Required manual approval is missing* — `design`'s `visual_design` step, when the change has a UI surface; confirm the report shows the approval was actually obtained, not silently assumed.

**Blind Re-Score applies after every one of this process's 8 stages, not selectively.** Confirmed directly: `skills/plan/stage.yaml`, `skills/adr-drafting/stage.yaml`, `skills/design/stage.yaml`, `skills/implementation/stage.yaml`, `skills/code-review/stage.yaml`, `skills/verification/stage.yaml`, `skills/acceptance/stage.yaml`, and `skills/knowledge-maintenance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check each stage's `Blind Re-Score` field per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied item by item: ADR drafted and approved before `technical_design` started (verified, not assumed, per the ADR-approval gate above); acceptance result recorded; `process-state.yaml` updated if the conductor is installed and initialized against this target; documentation validation evidence recorded. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for deciding whether a stage's self-report is actually good enough to advance on, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract at every stage transition and the Blind Re-Score practice.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence per the shared Dispatch mechanics above, requiring the Structured stage result block back.
3. Before dispatching `design` specifically, independently confirm the ADR's lifecycle status is `Approved` per the ADR-approval gate — do not proceed on `adr_drafting`'s self-report alone.
4. After each dispatch, apply the shared Deciding whether to advance rules, including the Blind Re-Score check.
5. Stop immediately on `blocked` or `failure`.
6. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
7. If you are re-reading this command after `commands/architecture-change.process.yaml` changed, trust what you just read above over memory of a previous run.
