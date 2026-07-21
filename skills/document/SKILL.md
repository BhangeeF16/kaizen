---
name: document
description: "Use when a change has already landed and the knowledge base itself needs to catch up end-to-end — 'canonicalize the docs for this change', 'update manifests and links after this move', 'refresh the vector index and accept the documentation update'. This is the Documentation process orchestrator — distinct from the `ai-orchestration:documentation` STAGE skill it stacks (one stage among three here). It sequences `ai-orchestration:documentation`, `ai-orchestration:knowledge-maintenance`, and `ai-orchestration:acceptance` as isolated Agent-tool subagent dispatches. Do not use for a narrow single-stage request ('just canonicalize this one doc' — invoke `ai-orchestration:documentation` directly)."
---

# Document

The Documentation process canonicalizes documents, manifests, links, and vector context after a change, then repairs any drift found, then closes with an explicit accepted/blocked/returned decision — never silently assumed done because a file was edited.

A note on names: this skill (`document`, the **process**) is not the same thing as `ai-orchestration:documentation` (the **stage**) it dispatches as its first step. The process wraps the stage plus two more stages the stage skill alone does not cover.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `skills/document/process.yaml` every time this skill runs. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/document/process.yaml"`

## What this orchestrator does not replace

`manifests/process.manifest.yaml` today maps a verb ("document", "canonicalize") plus a target type to this process file. This skill does not consult that manifest at runtime — this skill's own `description` above is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one target whose documentation needs catching up (this process's own stop conditions include *canonical owner cannot be determined* — if it's unclear which document actually owns the fact in question, stop and ask rather than guess). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct stage if state already exists, otherwise start at this process's own `entry` (stage `documentation`, step `canonicalize_documents`).

## Dispatch mechanics

For each stage in the live-injected `stages` list above, in order:

1. **Compose one dispatch prompt** telling the subagent: (a) the resolved target and what change its documentation needs to catch up to; (b) to use the `Skill` tool to invoke `ai-orchestration:documentation` for `documentation`, `ai-orchestration:knowledge-maintenance` for `knowledge_maintenance`, `ai-orchestration:acceptance` for `acceptance`, and follow each one's injected content exactly; (c) evidence and residual risks carried forward from prior stages; (d) its job is this one stage only; (e) to end its turn with exactly the Structured stage result block below.
2. **Dispatch via the `Agent` tool, synchronously, one stage at a time**, `run_in_background: false`, `subagent_type: general-purpose`.
3. **Read the report skeptically** — a `documentation` stage reporting `pass` while active links still point at a moved/deleted path (this process's own stop condition: *active links would point to missing paths*) is not a pass.

## Structured stage result

    ## Stage Result: <stage id, e.g. documentation>
    - Skill invoked: ai-orchestration:<skill name>
    - Final step reached: <step id>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list of what was produced and where it lives>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose>

A missing or malformed report is treated as `failure`.

## Deciding whether to advance

Same binding rules as every process orchestrator in this plugin: `pass` advances; `pass_with_risks` advances with the risk re-carried forward; `blocked` stops and surfaces the question verbatim; `failure` stops, retried once only after human confirmation.

**Blind Re-Score applies after all three of this process's stages.** `skills/documentation/stage.yaml`, `skills/knowledge-maintenance/stage.yaml`, and `skills/acceptance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Check each stage's own `Blind Re-Score` field before accepting `pass`/`pass_with_risks`.

**Stop conditions, applied concretely:**

- *Canonical owner cannot be determined* — if `documentation`'s own report can't say where a fact's single canonical home is, stop rather than let it invent one or duplicate the fact across two owners.
- *Active links would point to missing paths* — if the change under documentation moved or deleted a path, confirm every active reference to it was repaired, not just noted, before treating `documentation` as passed.
- *Generated context cannot be refreshed when required* — if the vector index genuinely cannot be refreshed (tooling unavailable, not just "not run yet"), stop and record why explicitly rather than silently treating the run as complete without it.

## Completion

Do not report the run `completed` until `acceptance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied: documentation validation evidence recorded; manifest path validation recorded, but only when manifests actually changed; vector refresh evidence recorded, but only when meaningful docs actually changed. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:documentation-standards`** and **`ai-orchestration:governance`** — this process's whole point is enforcing what these two meta-skills define (front matter, lifecycle statuses, canonical ownership, the Documentation Quality Gates), so both dispatched subagents and this orchestrator's own read of their reports should hold the same standard, not a looser one.
- **`ai-orchestration:reasoning`** — for judging whether a canonical-owner conflict is genuinely material, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the mandatory Blind Re-Score practice at all three stages.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence as one synchronous `Agent`-tool call, requiring the Structured stage result block back.
3. Apply Deciding whether to advance, including the Blind Re-Score check, after every dispatch.
4. Stop immediately on `blocked` or `failure`.
5. Once `acceptance` passes, verify `completion.requires` item by item, accounting for which parts were conditionally required, before reporting the run `completed`.
6. If you are re-reading this skill after `skills/document/process.yaml` changed, trust what you just read above over memory of a previous run.
