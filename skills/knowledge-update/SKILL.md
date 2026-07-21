---
name: knowledge-update
description: "Use when a requirement or fact needs to be captured, cleared by both Business Analyst and Solution Architect, and promoted into its canonical knowledge destination — with NO feature slice, technical design, or implementation involved: 'record this requirement update', 'capture and promote this knowledge change', 'this is a knowledge-only update, not a feature'. This is the Knowledge Update process orchestrator — distinct from `ai-orchestration:knowledge-maintenance` (the stage that repairs drift in an existing knowledge base) and from `ai-orchestration:plan`/`ai-orchestration:design` run in full (this process runs only specific steps from those two stages, never their complete sequence). Do not use once a technical design or implementation decision is actually needed — this process's own stop conditions require redirecting to `ai-orchestration:develop` or `ai-orchestration:discover` at that point."
---

# Knowledge Update

Knowledge Update captures a requirement, has it cleared by both Business Analyst and Solution Architect, and promotes it into its canonical destination — nothing more. It is the one process orchestrator in this plugin that does **not** dispatch a full stage skill's entire step sequence: it dispatches only a named subset of steps from `planning` and only a named subset from `design`, and instructs each dispatched subagent explicitly to stop at that subset's boundary rather than continuing on to the rest of that stage's own steps.

The exact step subset, entry point, completion criteria, and stop conditions are read live from `skills/knowledge-update/process.yaml` every time this skill runs — including its own `step_scope` field, which exists specifically because this process is not a full run of `planning` or `design`. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/knowledge-update/process.yaml"`

## What this orchestrator does not replace

`manifests/process.manifest.yaml` today maps a verb ("update", "record") plus a target type to this process file. This skill does not consult that manifest at runtime — this skill's own `description` above is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one requirement or knowledge item this run is about (this process's own stop conditions include *target does not resolve uniquely* and *canonical destination folder cannot be determined* — either is a reason to stop and ask). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct point if state already exists, otherwise start at this process's own `entry` (stage `planning`, step `gather_requirements`).

**Before dispatching anything else, check whether this request actually belongs here at all.** This process's own stop condition — *the requirement actually requires a technical design or implementation decision, not just a knowledge update* — is not a formality: if what's being asked for needs `technical_design`, `security_architecture_review`, or any implementation work, this is the wrong process entirely. Stop and say so, naming `ai-orchestration:develop` or `ai-orchestration:discover` as the likely correct one, rather than forcing a design/implementation-shaped request through a knowledge-only sequence.

## Dispatch mechanics — step-scoped, not stage-scoped

This is the critical difference from every other process orchestrator in this plugin: **do not tell a dispatched subagent to run the whole `planning` or `design` stage skill.** The live-injected `step_scope` above is explicit: from `planning`, run only `gather_requirements`, `resolve_open_questions`, and `promote_to_product_knowledge` — never `planning_security_scope` or `planning_review`. From `design`, run only `clarify_requirements` and `finalize_promoted_knowledge` — never `visual_design`, `detailed_prototypes`, `technical_design`, `security_architecture_review`, `testability_review`, `delivery_slice`, or `design_review`. Those excluded steps exist to ready a feature for implementation, which this process's own purpose explicitly does not do.

For each of the two step-groups, in order (`planning`'s three steps, then `design`'s two):

1. **Compose one dispatch prompt** telling the subagent: (a) the resolved target and the specific requirement being captured; (b) to use the `Skill` tool to invoke `ai-orchestration:plan` (for the planning step-group) or `ai-orchestration:design` (for the design step-group), but **explicitly and by name limit it to only the listed steps for this dispatch** — quote the exact step-scope restriction from the live-injected content above so the dispatched subagent cannot mistake this for a request to run the full stage; (c) evidence carried forward from the prior step-group; (d) its job is only the named steps, nothing past them, even if the invoked skill's own content would otherwise continue further; (e) to end its turn with exactly the Structured stage result block below, using the step-group's own final step id as `Final step reached`.
2. **Dispatch via the `Agent` tool, synchronously**, `run_in_background: false`, `subagent_type: general-purpose`.
3. **Read the report skeptically** — specifically confirm the subagent actually respected the step-scope restriction and did not silently continue into an excluded step (e.g. drifting into `technical_design` because the invoked `ai-orchestration:design` skill's own content describes it next). If it did, treat the report as `failure` regardless of what `Result` field it claims — a subagent that overruns its own step-scope has broken this process's central guarantee.

## Structured stage result

    ## Stage Result: <step-group label, e.g. "planning (gather_requirements / resolve_open_questions / promote_to_product_knowledge)">
    - Skill invoked: ai-orchestration:<skill name>
    - Final step reached: <step id — must be one of the step-scope's own named steps>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list of what was produced and where it lives>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose, including explicit confirmation the step-scope boundary was respected>

A missing or malformed report is treated as `failure`, and so is a report whose `Final step reached` names a step outside this run's own step-scope.

## Deciding whether to advance

Same binding rules as every process orchestrator in this plugin: `pass` advances to the design step-group; `pass_with_risks` advances with the risk re-carried forward; `blocked` stops and surfaces the question verbatim — this is directly this process's own stop condition *a Solution-Architect open question from clarify_requirements is unresolved*, not a generic rule; `failure` stops, retried once only after human confirmation.

Per this process's own `draft_state` note (live-injected above): a requirement promoted by Business Analyst but not yet cleared by Solution Architect stays in `Requirements` (draft) lifecycle status, and the target's own recorded status stays `in_progress` — do not report this process, or the target document, as complete/`Approved` until the design step-group's `finalize_promoted_knowledge` has genuinely run with zero unresolved Solution-Architect questions.

**Blind Re-Score applies to both step-groups.** Both `skills/plan/stage.yaml` and `skills/design/stage.yaml` define `gate_defaults: { minimum_score: 80, preferred_score: 90 }` at the stage level — this process's use of a subset of each stage's steps does not exempt it from the same gate. Check the `Blind Re-Score` field on each step-group's report before accepting `pass`/`pass_with_risks`.

**Stop conditions, applied concretely:**

- *Target does not resolve uniquely* / *canonical destination folder cannot be determined* — checked once, before the first dispatch.
- *The requirement conflicts with an existing business rule or decision and the conflict is unresolved* — stop and ask rather than silently picking a side.
- *A Solution-Architect open question from clarify_requirements is unresolved* — this is this process's own version of the generic "blocked" rule above, named explicitly because it's the specific gate between draft and finalized.
- *The requirement actually requires a technical design or implementation decision, not just a knowledge update* — checked before the first dispatch (Resolving the target, above) and again if it only becomes apparent mid-run — stop rather than letting the process quietly grow into a design/implementation effort it was never scoped for.

## Completion

Do not report the run `completed` until every item in this process's own `completion.requires` is genuinely satisfied, checked one by one, not assumed because the design step-group passed: requirement register recorded with every row classified; Business-Analyst open questions resolved and `blocking_questions` cleared; every resolved row promoted into its canonical folder in draft (`Requirements`) status; Solution-Architect open questions raised against the promoted register and resolved (or explicitly recorded that none were raised); every promoted document finalized — lifecycle status flipped from `Requirements` to `Approved` — with its destination folder README index updated; requirement-register rows marked finalized. Produce a final summary: both step-groups' results and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for the in-or-out-of-scope judgment call (Resolving the target, above) and for the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract, the `draft_state` discipline above, and the mandatory Blind Re-Score practice on both step-groups.

## Instructions

1. Resolve the target and confirm this request genuinely belongs to a knowledge update, not a design/implementation effort, before dispatching anything.
2. Dispatch the `planning` step-group (`gather_requirements`, `resolve_open_questions`, `promote_to_product_knowledge` only), requiring the Structured stage result block back and confirming the step-scope boundary was respected.
3. Dispatch the `design` step-group (`clarify_requirements`, `finalize_promoted_knowledge` only) the same way, applying Deciding whether to advance including the Blind Re-Score check.
4. Stop immediately on `blocked` or `failure`, including a report that overran its own step-scope.
5. Verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this skill after `skills/knowledge-update/process.yaml` changed, trust what you just read above over memory of a previous run.
