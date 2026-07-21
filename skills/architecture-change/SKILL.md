---
name: architecture-change
description: "Use when a request is a genuine architecture change or migration — 'change our architecture to X', 'migrate this system from Y to Z', or any change whose blast radius is a system-wide decision rather than one feature's own implementation. This is the Architecture Change process orchestrator — it sequences eight stage skills, inserting `ai-orchestration:adr-drafting` between planning and design (unlike `ai-orchestration:develop`'s seven-stage sequence, which has no ADR step) as isolated Agent-tool subagent dispatches. Do not use for an ordinary feature with no system-wide decision at stake (use `ai-orchestration:develop` instead) — this process exists specifically because a recorded, approved decision must exist before technical design elaborates it."
---

# Architecture Change

The Architecture Change process runs an architecture change or migration through a mandatory recorded decision — an Architecture Decision Record — before technical design begins, then the same implementation-through-knowledge-maintenance sequence `ai-orchestration:develop` uses. It never lets technical design start on an unapproved decision, and it never treats the ADR step as optional or skippable because the requester seems confident about the answer already.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `skills/architecture-change/process.yaml` every time this skill runs, including its own `step_scope` narrative explaining exactly where `adr_drafting` sits in the sequence relative to `planning` and `design`. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/architecture-change/process.yaml"`

## What this orchestrator does not replace

`manifests/process.manifest.yaml` today maps a verb ("change architecture", "migrate") plus a target type ("architecture_change") to this process file. This skill does not consult that manifest at runtime — this skill's own `description` above is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one architecture change or cross-cutting concern this run is about (this process's own stop condition — *target capability or cross-cutting concern does not resolve uniquely* — is stricter than an ordinary feature's target resolution precisely because the blast radius here is bigger). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct stage if state already exists, otherwise start at this process's own `entry` (stage `planning`, step `gather_requirements`).

## Dispatch mechanics

For each stage in the live-injected `stages` list above, in order — `planning`, `adr_drafting`, `design`, `implementation`, `code_review`, `verification`, `acceptance`, `knowledge_maintenance`:

1. **Compose one dispatch prompt** telling the subagent: (a) the resolved target and a concise summary of the architecture change or migration; (b) to use the `Skill` tool to invoke that stage's own plugin-qualified skill — `ai-orchestration:plan` for `planning`, `ai-orchestration:adr-drafting` for `adr_drafting`, `ai-orchestration:design` for `design`, `ai-orchestration:implementation` for `implementation`, `ai-orchestration:code-review` for `code_review`, `ai-orchestration:verification` for `verification`, `ai-orchestration:acceptance` for `acceptance`, `ai-orchestration:knowledge-maintenance` for `knowledge_maintenance` — and follow its injected content exactly; (c) evidence and residual risks carried forward from prior stages, **including, once `adr_drafting` has run, the ADR's own file path and its Approved status explicitly** — every later stage's dispatch prompt should be able to point at the approved decision, not re-derive or re-argue it; (d) its job is this one stage only; (e) to end its turn with exactly the Structured stage result block below.
2. **Dispatch via the `Agent` tool, synchronously, one stage at a time**, `run_in_background: false`, `subagent_type: general-purpose` — never parallel; this sequence is strictly linear, and `design`'s own `clarify_requirements`/`technical_design` steps must not begin until `adr_drafting`'s `adr_review` has flipped the drafted ADR's lifecycle status from `Design` to `Approved` (this process's own stop condition, checked explicitly below, not left implicit).
3. **Read the report skeptically.** Before dispatching `design`, explicitly re-confirm the ADR's own lifecycle status is `Approved`, not merely that `adr_drafting`'s report said `pass` — a self-report and a genuinely flipped lifecycle status are not automatically the same thing, and this is the one check in this process that most directly protects against the failure mode the whole ADR step exists to prevent.

## Structured stage result

    ## Stage Result: <stage id, e.g. adr_drafting>
    - Skill invoked: ai-orchestration:<skill name>
    - Final step reached: <step id, e.g. adr_review>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list of what was produced and where it lives — for adr_drafting, must include the ADR's own file path and its confirmed lifecycle status>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose>

A missing or malformed report is treated as `failure`.

## Deciding whether to advance

Same binding rules as every process orchestrator in this plugin: `pass` advances, carrying evidence forward; `pass_with_risks` advances with the risk re-carried into every later dispatch; `blocked` stops and surfaces the question verbatim; `failure` (including a missing/malformed report) stops, retried once only after human confirmation.

**Blind Re-Score applies after every one of this process's 8 stages, not selectively.** Confirmed directly: `skills/plan/stage.yaml`, `skills/adr-drafting/stage.yaml`, `skills/design/stage.yaml`, `skills/implementation/stage.yaml`, `skills/code-review/stage.yaml`, `skills/verification/stage.yaml`, `skills/acceptance/stage.yaml`, and `skills/knowledge-maintenance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Check each stage's own `Blind Re-Score` field before accepting a `pass`/`pass_with_risks`.

**Stop conditions, applied concretely:**

- *Target capability or cross-cutting concern does not resolve uniquely* — checked once, before the first dispatch.
- *Technical_design begins before the ADR reaches Approved lifecycle status* — this is the process's own central guarantee: before dispatching `design`, independently confirm the ADR's lifecycle status is `Approved` (Read the file, don't take the self-report's word alone), and if it is not, stop here rather than let `design` begin on an unapproved decision.
- *Planning or design evidence is missing before implementation* — before dispatching `implementation`, confirm `planning`, `adr_drafting`, and `design` all reported `pass` or `pass_with_risks`.
- *Material unknown remains unanswered* — any stage report carrying a non-empty `Blocking Questions` list that wasn't resolved before that report was finalized.
- *Required manual approval is missing* — some stages have a hardcoded human checkpoint inside their own sequence (`design`'s `visual_design` step, when the change has a UI surface); confirm the report shows the approval was actually obtained, not silently assumed.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied item by item: ADR drafted and approved before `technical_design` started (verified, not assumed, per the stop condition above); acceptance result recorded; `process-state.yaml` updated if the conductor is installed and initialized against this target; documentation validation evidence recorded. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for deciding whether a stage's self-report is actually good enough to advance on, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract at every stage transition and the mandatory Blind Re-Score practice on all 8 stages.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence as one synchronous `Agent`-tool call, requiring the Structured stage result block back.
3. Before dispatching `design` specifically, independently confirm the ADR's lifecycle status is `Approved` — do not proceed on `adr_drafting`'s self-report alone.
4. After each dispatch, apply Deciding whether to advance in full, including the Blind Re-Score check.
5. Stop immediately on `blocked` or `failure`.
6. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
7. If you are re-reading this skill after `skills/architecture-change/process.yaml` changed, trust what you just read above over memory of a previous run.
