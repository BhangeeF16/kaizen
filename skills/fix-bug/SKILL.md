---
name: fix-bug
description: "Use when a request is about a defect in existing behavior — 'fix this bug', 'this is broken, reproduce and fix it', 'X throws an error, resolve it', or any report of behavior that contradicts what's already documented or expected. This is the Bug Fix process orchestrator — it does not do any one stage's work itself; it sequences six stage skills (`ai-orchestration:debugging`, `ai-orchestration:implementation`, `ai-orchestration:code-review`, `ai-orchestration:verification`, `ai-orchestration:acceptance`, `ai-orchestration:knowledge-maintenance`) as isolated Agent-tool subagent dispatches, in order. Do not use for a brand-new feature (use `ai-orchestration:develop`) or for a narrow single-stage request ('just debug this' — invoke `ai-orchestration:debugging` directly)."
---

# Fix Bug

The Bug Fix process reproduces or inspects a real failure, isolates and fixes its root cause, verifies the fix, accepts it, and records the knowledge update — never jumping straight to a code change on a guessed cause. It never skips a stage, never advances past one on a self-report alone, and never guesses the answer to a blocking or material-unknown question on the requester's behalf.

The exact stage sequence, entry point, completion criteria, and stop conditions for this process are read live from `skills/fix-bug/process.yaml` every time this skill runs — there is no separate paraphrased copy of it anywhere. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/fix-bug/process.yaml"`

## What this orchestrator does not replace

`manifests/process.manifest.yaml` today maps a verb ("fix", "resolve") plus a target type ("bug") to this process file. This skill does not consult that manifest at runtime — per this plugin's established skill-stacking design, this skill's own `description` above is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one bug artifact this run is about. This process's own first stop condition is *bug artifact does not resolve to a canonical source* — if the request names no specific failure, or could plausibly mean more than one, stop and ask rather than guessing. Load **`ai-orchestration:delivery-governance`** and read the target's current state (README `## Status` block, `.delivery-status.yaml`, or `process-state.yaml`). Resume at the correct stage if state already exists; otherwise start at this process's own `entry` (stage `debugging`, step `reproduce_failure`).

## Dispatch mechanics

For each stage in the live-injected `stages` list above, in order:

1. **Compose one dispatch prompt** telling the subagent: (a) the resolved bug target and a concise description of the reported failure; (b) to use the `Skill` tool to invoke that stage's own plugin-qualified skill — `ai-orchestration:debugging` for `debugging`, `ai-orchestration:implementation` for `implementation`, `ai-orchestration:code-review` for `code_review`, `ai-orchestration:verification` for `verification`, `ai-orchestration:acceptance` for `acceptance`, `ai-orchestration:knowledge-maintenance` for `knowledge_maintenance` — and follow its injected content exactly; (c) evidence and residual risks carried forward from prior stages; (d) its job is this one stage only; (e) to end its turn with exactly the Structured stage result block below.
2. **Dispatch via the `Agent` tool, synchronously, one stage at a time**, `run_in_background: false`, `subagent_type: general-purpose` — never parallel, this sequence is strictly linear (`implementation` cannot start before `debugging` has demonstrated a real root cause).
3. **Read the report skeptically.** A stage claiming `pass` on a root cause it never actually demonstrated (this process's own stop condition: *root cause is speculative*) is not a pass — check the evidence, not just the word.

## Structured stage result

    ## Stage Result: <stage id, e.g. debugging>
    - Skill invoked: ai-orchestration:<skill name>
    - Final step reached: <step id>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list of what was produced and where it lives>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose>

A missing or malformed report is treated as `failure` — never interpreted charitably.

## Deciding whether to advance

Same binding rules as every process orchestrator in this plugin: `pass` advances (carrying evidence forward); `pass_with_risks` advances but the risk must be re-carried into every later dispatch, not dropped; `blocked` stops and surfaces the question verbatim, never answered on the requester's behalf; `failure` (including a missing/malformed report) stops, and any retry happens once, only after a human confirms the corrective action, with the failure's specifics fed into the new dispatch.

**Blind Re-Score applies after every one of this process's 6 stages, not selectively.** Confirmed directly: `skills/debugging/stage.yaml`, `implementation.stage.yaml`, `code-review.stage.yaml`, `verification.stage.yaml`, `acceptance.stage.yaml`, and `knowledge-maintenance.stage.yaml` all define `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Check each stage's own `Blind Re-Score` field before accepting a `pass`/`pass_with_risks`; if it reads `NOT performed`, do not silently advance — either send the stage back to run it genuinely, or perform the findings-then-score dispatch pair yourself, per `delivery-governance`'s worked mechanism.

**Stop conditions, applied concretely:**

- *Bug artifact does not resolve to a canonical source* — checked once, before the first dispatch.
- *Failure cannot be reproduced or inspected* — if `debugging`'s own report cannot demonstrate the failure at all (not merely describe it secondhand), stop rather than let `implementation` guess at a fix for something never actually observed.
- *Root cause is speculative* — a `debugging` report whose root cause is an untested hypothesis, not a demonstrated one, does not clear this process's own bar even if the stage itself self-reports `pass`.
- *Fix changes scope beyond the defect* — if `implementation`'s or `code_review`'s report shows changes unrelated to the actual defect, stop and ask whether that expanded scope is genuinely intended before letting `verification` proceed against a moving target.

## Completion

Do not report the run `completed` until `knowledge_maintenance` reports `pass`/`pass_with_risks` and this process's own `completion.requires` list is satisfied item by item: reproduction or inspected-failure evidence recorded, fix evidence recorded, regression validation recorded, and acceptance result recorded. Produce a final summary: every stage's result and evidence, every residual risk still open, explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for judging whether a self-reported root cause is actually demonstrated versus merely plausible, and for the self-critique pass before declaring the run complete.
- **`ai-orchestration:delivery-governance`** — for the state contract at the start of the run and at every transition, and for the mandatory Blind Re-Score practice at all six stages.

## Instructions

1. Resolve the bug target and its current recorded state before dispatching anything.
2. Dispatch each stage in the live-injected sequence as one synchronous `Agent`-tool call, requiring the Structured stage result block back.
3. Apply Deciding whether to advance, including the Blind Re-Score check, after every dispatch.
4. Stop immediately on `blocked` or `failure` — surface exactly what is blocking; do not dispatch the next stage "just to see."
5. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
6. If you are re-reading this skill after `skills/fix-bug/process.yaml` changed, trust what you just read above over memory of a previous run.
