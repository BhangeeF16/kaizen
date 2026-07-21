---
description: Prove already-existing work behaves as claimed (tests, docs, manifest checks) and reach an acceptance decision, WITHOUT adding new scope. Not for building or fixing something new (use /develop or /fix-bug) — this proves work that already exists.
argument-hint: [verification target or claim]
---

# Verify

The Verification process proves already-existing work behaves as claimed — tests, failure paths, security evidence, documentation validity — reaches an accepted/blocked/returned decision, and records the resulting knowledge update. It never adds new scope to prove a point, and it never treats an untested claim as evidence.

A note on names: this command (`/verify`, the **process**) is not the same thing as `ai-orchestration:verification` (the **stage**) it dispatches as its first step. The process wraps the stage plus two more stages the stage skill alone does not cover.

The exact stage sequence, entry point, completion criteria, and stop conditions are read live from `commands/verify.process.yaml` every time this command runs. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/verify.process.yaml"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/verify` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one verification target (this process's own stop condition — *verification target does not resolve uniquely* — applies here just as directly as it does at the start of any other process). Load **`ai-orchestration:delivery-governance`** and read the target's current state; resume at the correct stage if state already exists, otherwise start at this process's own `entry` (stage `verification`, step `test_evidence_review`).

## Dispatch mechanics

For each stage in the live-injected `stages` list above, in order:

1. **Compose one dispatch prompt** telling the subagent: (a) the resolved target and exactly what claim is being verified; (b) to use the `Skill` tool to invoke `ai-orchestration:verification` for `verification`, `ai-orchestration:acceptance` for `acceptance`, `ai-orchestration:knowledge-maintenance` for `knowledge_maintenance`, and follow each one's injected content exactly, **explicitly instructing it not to expand scope beyond proving the existing work**; (c) evidence and residual risks carried forward from prior stages; (d) its job is this one stage only; (e) to end its turn with exactly the Structured stage result block below.
2. **Dispatch via the `Agent` tool, synchronously, one stage at a time**, `run_in_background: false`, `subagent_type: general-purpose`.
3. **Read the report skeptically** — a `verification` stage claiming security-sensitive behavior is proven without negative-path evidence (this process's own stop condition: *security-sensitive behavior lacks negative validation*) is not a pass no matter how confident the self-report reads.

## Structured stage result

    ## Stage Result: <stage id, e.g. verification>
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

Same binding rules as every process command in this plugin: `pass` advances; `pass_with_risks` advances with the risk re-carried forward; `blocked` stops and surfaces the question verbatim; `failure` stops, retried once only after human confirmation.

**Blind Re-Score applies after all three of this process's stages.** `skills/verification/stage.yaml`, `skills/acceptance/stage.yaml`, and `skills/knowledge-maintenance/stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Check each stage's own `Blind Re-Score` field before accepting `pass`/`pass_with_risks`.

**Stop conditions, applied concretely:**

- *Required evidence is missing* — a stage asserting a claim with no evidence entry to back it is not passing-shaped, regardless of its self-reported `Result`.
- *Verification target does not resolve uniquely* — checked once, before the first dispatch.
- *Security-sensitive behavior lacks negative validation* — if the target touches auth, tenant isolation, or another security-sensitive surface, confirm `verification`'s report includes evidence of what happens when the check is violated, not only when it succeeds, before accepting its result.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` is satisfied: verification evidence recorded; acceptance result recorded; residual risks recorded, explicitly, even if the list is empty. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for judging whether evidence genuinely supports a claimed result, and the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract and the mandatory Blind Re-Score practice at all three stages.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence as one synchronous `Agent`-tool call, requiring the Structured stage result block back.
3. Apply Deciding whether to advance, including the Blind Re-Score check, after every dispatch.
4. Stop immediately on `blocked` or `failure`.
5. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this command after `commands/verify.process.yaml` changed, trust what you just read above over memory of a previous run.
