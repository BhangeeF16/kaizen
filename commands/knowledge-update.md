---
description: Capture a requirement, clear it by both Business Analyst and Solution Architect, and promote it into its canonical knowledge destination — NO feature slice, technical design, or implementation involved. Not for once a technical design or implementation decision is actually needed (use /develop or /discover instead).
argument-hint: [requirement or knowledge item]
---

# Knowledge Update

Knowledge Update captures a requirement, has it cleared by both Business Analyst and Solution Architect, and promotes it into its canonical destination — nothing more. It is the one process command in this plugin that does **not** dispatch a full stage skill's entire step sequence: it dispatches only a named subset of steps from `planning` and only a named subset from `design`, and instructs each dispatched subagent explicitly to stop at that subset's boundary rather than continuing on to the rest of that stage's own steps. This is the command's central departure from the shared Dispatch mechanics — read this file's own Dispatch mechanics section below in full before dispatching anything, not just the shared reference.

The exact step subset, entry point, completion criteria, and stop conditions are read live from `commands/knowledge-update.process.yaml` every time this command runs — including its own `step_scope` field. The Structured stage result contract, and the pass/pass_with_risks/blocked/failure advancement rules, are still the shared ones in `skills/_shared/orchestrator-conduct.md`, injected below — only the dispatch scope itself differs.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/knowledge-update.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/knowledge-update` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one requirement or knowledge item this run is about (this process's own stop conditions include *target does not resolve uniquely* and *canonical destination folder cannot be determined* — either is a reason to stop and ask). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct point if state already exists, otherwise start at this process's own `entry` (stage `planning`, step `gather_requirements`).

**Before dispatching anything else, check whether this request actually belongs here at all.** This process's own stop condition — *the requirement actually requires a technical design or implementation decision, not just a knowledge update* — is not a formality: if what's being asked for needs `technical_design`, `security_architecture_review`, or any implementation work, this is the wrong process entirely. Stop and say so, naming `/develop` or `/discover` as the likely correct one.

## Dispatch mechanics — step-scoped, not stage-scoped

This overrides the shared Dispatch mechanics' stage-to-skill mapping and per-stage dispatch: **do not tell a dispatched subagent to run the whole `planning` or `design` stage skill.** The live-injected `step_scope` above is explicit: from `planning`, run only `gather_requirements`, `resolve_open_questions`, and `promote_to_product_knowledge` — never `planning_security_scope` or `planning_review`. From `design`, run only `clarify_requirements` and `finalize_promoted_knowledge` — never `visual_design`, `detailed_prototypes`, `technical_design`, `security_architecture_review`, `testability_review`, `delivery_slice`, or `design_review`. Those excluded steps exist to ready a feature for implementation, which this process's own purpose explicitly does not do.

For each of the two step-groups, in order (`planning`'s three steps, then `design`'s two): compose one dispatch prompt telling the subagent to invoke `ai-orchestration:plan` or `ai-orchestration:design` but **explicitly and by name limit it to only the listed steps for this dispatch** — quote the exact step-scope restriction from the live-injected content above so the dispatched subagent cannot mistake this for a request to run the full stage. Dispatch via the `Agent` tool synchronously, `subagent_type: general-purpose`, exactly as the shared mechanics describe. Use the step-group's own final step id as the Structured stage result's `Final step reached`, and its label (e.g. `"planning (gather_requirements / resolve_open_questions / promote_to_product_knowledge)"`) as the result block's stage identifier.

**Read the report skeptically — specifically confirm the subagent actually respected the step-scope restriction** and did not silently continue into an excluded step. If it did, treat the report as `failure` regardless of what `Result` field it claims — a subagent that overruns its own step-scope has broken this process's central guarantee. A report whose `Final step reached` names a step outside this run's own step-scope is treated as `failure` the same way a missing/malformed report is under the shared reporting contract.

## Stop conditions, applied concretely

- *Target does not resolve uniquely* / *canonical destination folder cannot be determined* — checked once, before the first dispatch.
- *The requirement conflicts with an existing business rule or decision and the conflict is unresolved* — stop and ask rather than silently picking a side.
- *A Solution-Architect open question from clarify_requirements is unresolved* — this is this process's own version of the shared `blocked` rule, named explicitly because it's the specific gate between draft and finalized.
- *The requirement actually requires a technical design or implementation decision, not just a knowledge update* — checked before the first dispatch and again if it only becomes apparent mid-run.

Per this process's own `draft_state` note (live-injected above): a requirement promoted by Business Analyst but not yet cleared by Solution Architect stays in `Requirements` (draft) lifecycle status, and the target's own recorded status stays `in_progress` — do not report this process, or the target document, as complete/`Approved` until the design step-group's `finalize_promoted_knowledge` has genuinely run with zero unresolved Solution-Architect questions.

**Blind Re-Score applies to both step-groups.** Both `skills/plan/stage.yaml` and `skills/design/stage.yaml` define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` at the stage level — this process's use of a subset of each stage's steps does not exempt it from the same gate, per the shared practice above.

## Completion

Do not report the run `completed` until every item in this process's own `completion.requires` is genuinely satisfied, checked one by one: requirement register recorded with every row classified; Business-Analyst open questions resolved and `blocking_questions` cleared; every resolved row promoted into its canonical folder in draft (`Requirements`) status; Solution-Architect open questions raised against the promoted register and resolved (or explicitly recorded that none were raised); every promoted document finalized — lifecycle status flipped from `Requirements` to `Approved` — with its destination folder README index updated; requirement-register rows marked finalized. Produce a final summary: both step-groups' results and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for the in-or-out-of-scope judgment call (Resolving the target, above) and for the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract, the `draft_state` discipline above, and the Blind Re-Score practice on both step-groups.

## Instructions

1. Resolve the target and confirm this request genuinely belongs to a knowledge update, not a design/implementation effort, before dispatching anything.
2. Dispatch the `planning` step-group (`gather_requirements`, `resolve_open_questions`, `promote_to_product_knowledge` only), requiring the Structured stage result block back and confirming the step-scope boundary was respected.
3. Dispatch the `design` step-group (`clarify_requirements`, `finalize_promoted_knowledge` only) the same way, applying the shared Deciding whether to advance rules including the Blind Re-Score check.
4. Stop immediately on `blocked` or `failure`, including a report that overran its own step-scope.
5. Verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this command after `commands/knowledge-update.process.yaml` changed, trust what you just read above over memory of a previous run.
