---
description: Canonicalize documents, manifests, links, and vector context after a change has already landed, then repair drift, then close with an accept/block/return decision. Not for a single-stage request ("just canonicalize this one doc" — invoke ai-orchestration:documentation directly).
argument-hint: [target whose documentation needs catching up]
---

# Document

The Documentation process canonicalizes documents, manifests, links, and vector context after a change, then repairs any drift found, then closes with an explicit accepted/blocked/returned decision — never silently assumed done because a file was edited.

A note on names: this command (`/document`, the **process**) is not the same thing as `ai-orchestration:documentation` (the **stage**) it dispatches as its first step. The process wraps the stage plus two more stages the stage skill alone does not cover.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/document.process.yaml` every time this command runs. Dispatch mechanics, the structured reporting contract, and advancement rules are shared across every process-orchestrator command in this plugin — defined once in `skills/_shared/orchestrator-conduct.md`, injected below. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/document.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/document` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one target whose documentation needs catching up (this process's own stop conditions include *canonical owner cannot be determined* — if it's unclear which document actually owns the fact in question, stop and ask rather than guess). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct stage if state already exists, otherwise start at this process's own `entry` (stage `documentation`, step `canonicalize_documents`).

## Stop conditions, applied concretely

- *Canonical owner cannot be determined* — if `documentation`'s own report can't say where a fact's single canonical home is, stop rather than let it invent one or duplicate the fact across two owners.
- *Active links would point to missing paths* — if the change under documentation moved or deleted a path, confirm every active reference to it was repaired, not just noted, before treating `documentation` as passed.
- *Generated context cannot be refreshed when required* — if the vector index genuinely cannot be refreshed (tooling unavailable, not just "not run yet"), stop and record why explicitly rather than silently treating the run as complete without it.

**Blind Re-Score applies after all three of this process's stages.** `skills/documentation/stage.yaml`, `skills/knowledge-maintenance/stage.yaml`, and `skills/acceptance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check each stage's `Blind Re-Score` field per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report the run `completed` until `acceptance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied: documentation validation evidence recorded; manifest path validation recorded, but only when manifests actually changed; vector refresh evidence recorded, but only when meaningful docs actually changed. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:documentation-standards`** and **`ai-orchestration:governance`** — this process's whole point is enforcing what these two meta-skills define, so both dispatched subagents and this command's own read of their reports should hold the same standard, not a looser one.
- **`ai-orchestration:reasoning`** — for judging whether a canonical-owner conflict is genuinely material, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the Blind Re-Score practice.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence per the shared Dispatch mechanics above, requiring the Structured stage result block back.
3. Apply the shared Deciding whether to advance rules, including the Blind Re-Score check, after every dispatch.
4. Stop immediately on `blocked` or `failure`.
5. Once `acceptance` passes, verify `completion.requires` item by item, accounting for which parts were conditionally required, before reporting the run `completed`.
6. If you are re-reading this command after `commands/document.process.yaml` changed, trust what you just read above over memory of a previous run.
