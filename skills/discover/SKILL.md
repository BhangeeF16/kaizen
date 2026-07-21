---
name: discover
description: "Use when a request needs requirements gathered or a design explored WITHOUT entering implementation — 'scope this out', 'what would it take to build X', 'gather requirements for Y but don't build anything yet', 'do a discovery pass on Z'. This is the Discovery process orchestrator — it sequences up to two stage skills (`ai-orchestration:plan`, and `ai-orchestration:design` only when design is genuinely in scope) as isolated Agent-tool subagent dispatches. Do not use once implementation is meant to actually happen (use `ai-orchestration:develop` instead) — this process exists specifically to stop short of that."
---

# Discover

Discovery gathers or refines requirements, and optionally a technical design, without crossing into implementation. It is the one process orchestrator in this plugin whose own stage list can legitimately end after one stage — `design` is conditional, not mandatory, unlike every other process's fixed sequence.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `skills/discover/process.yaml` every time this skill runs. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/discover/process.yaml"`

## What this orchestrator does not replace

`manifests/process.manifest.yaml` today maps a verb ("discover", "scope") plus a target type to this process file. This skill does not consult that manifest at runtime — this skill's own `description` above is the routing mechanism.

## Resolving the target and whether design is in scope

Before dispatching anything: resolve exactly one target (this process's own stop conditions include *target does not resolve uniquely*, *business outcome is unclear*, and *target ownership is unclear* — any of these is a reason to stop and ask, not guess). Load **`ai-orchestration:delivery-governance`** and read the target's current state.

Unlike every other process orchestrator in this plugin, do not assume `design` runs just because it's listed above — this process's own `completion.requires` says design evidence is recorded "when design was in scope," meaning scope is a real decision, not a formality. After `planning` reports its result, decide explicitly (and say so in your running summary) whether the request actually calls for a design pass too, or whether requirements alone answer what was asked. If genuinely unsure, this is exactly the kind of judgment call the `reasoning` meta-skill's Materiality Triggers exist for — don't silently default to either skipping design or always running it.

## Dispatch mechanics

For each stage that is actually in scope (`planning` always; `design` only per the scope decision above):

1. **Compose one dispatch prompt** telling the subagent: (a) the resolved target and what this discovery pass is trying to answer; (b) to use the `Skill` tool to invoke `ai-orchestration:plan` for `planning` or `ai-orchestration:design` for `design`, and follow its injected content exactly, **explicitly noting this is a discovery-only run — do not let the dispatched stage assume implementation follows immediately**; (c) evidence carried forward from `planning` if dispatching `design`; (d) its job is this one stage only; (e) to end its turn with exactly the Structured stage result block below.
2. **Dispatch via the `Agent` tool, synchronously**, `run_in_background: false`, `subagent_type: general-purpose`.
3. **Read the report skeptically** — the same discipline every process orchestrator in this plugin applies.

## Structured stage result

    ## Stage Result: <stage id, e.g. planning>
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

`pass` advances (or, if `planning` just passed and design is out of scope, moves straight to Completion below); `pass_with_risks` advances with the risk re-carried forward; `blocked` stops and surfaces the question verbatim; `failure` stops, retried once only after human confirmation.

**Blind Re-Score applies to whichever of this process's stages actually run.** `skills/plan/stage.yaml` and `skills/design/stage.yaml` both define `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Check the `Blind Re-Score` field on each dispatched stage's report before accepting `pass`/`pass_with_risks`; if `NOT performed`, do not silently advance.

**Stop conditions, applied concretely:**

- *Target does not resolve uniquely* — checked once, before the first dispatch.
- *Business outcome is unclear* — if `planning`'s own report cannot state what the request is actually trying to achieve, stop rather than let a design pass elaborate an unclear goal.
- *Target ownership is unclear* — if it's not clear who owns the decision to accept this discovery's findings, stop and ask rather than assume.
- *User approval is required for scope decomposition* — if the target turns out to be larger than one discovery pass can meaningfully cover, stop and ask how to split it rather than silently narrowing scope.

## Completion

Do not report the run `completed` until this process's own `completion.requires` is satisfied: planning evidence recorded; design evidence recorded, but only when design was genuinely in scope (do not require it if the scope decision above legitimately excluded it); open questions recorded, explicitly, even if the list is empty. Produce a final summary: which stages actually ran and why, each one's result and evidence, every residual risk still open, and explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for the in-scope-or-not judgment call on `design`, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the mandatory Blind Re-Score practice on whichever stages actually run.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch `planning`; after its report, explicitly decide (and record) whether `design` is in scope.
3. Dispatch `design` only if it is, applying Deciding whether to advance including the Blind Re-Score check after each dispatch.
4. Stop immediately on `blocked` or `failure`.
5. Verify `completion.requires` item by item — accounting for whether `design` actually ran — before reporting the run `completed`.
6. If you are re-reading this skill after `skills/discover/process.yaml` changed, trust what you just read above over memory of a previous run.
