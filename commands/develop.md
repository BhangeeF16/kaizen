---
description: Run one feature target through the full SDLC (planning, design, implementation, code review, verification, acceptance, knowledge maintenance) as sequenced Agent-tool stage dispatches. Not for a single-stage request ("just review this diff") — invoke that stage's own skill directly instead.
argument-hint: [feature target or description]
---

# Develop

The Development process runs one feature target through the full SDLC, stage by stage, in the fixed order the process definition below declares. It never skips a stage, never advances past a stage on a self-report alone, and never guesses the answer to a blocking or material-unknown question on the requester's behalf. Its own job is narrow and specific: resolve one target, dispatch each stage as its own isolated subagent, read that subagent's structured result honestly and skeptically, and decide — using the same reasoning and delivery-governance discipline every stage itself already applies — whether the process is genuinely ready to move on.

The exact stage sequence, entry point, completion criteria, and stop conditions for this process are defined below. This content is read live from this plugin's own `commands/develop.process.yaml` every time this command runs — there is no separate paraphrased copy of it anywhere, so it cannot silently drift out of date the way a hand-maintained summary could. Follow the injected stage list, entry point, completion criteria, and stop conditions exactly as shown below, not as summarized in this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/develop.process.yaml"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` or re-implement a general verb-and-target routing engine — per this plugin's established design, this command's own `description` above plus explicit `/develop` invocation is the routing mechanism: Claude matches the description against a real request the same way it matches any command or skill, and the process's own stage sequence lives entirely in this file plus the live injection above, not in a shared manifest multiple files have to agree on. If this command was invoked for a target type this process's own `applies_to` (above) does not list, or for a request its own description does not genuinely match, stop and say so rather than forcing an unrelated request through the development sequence.

## Resolving the target

Before dispatching anything: resolve exactly one feature target this run is about (matching this workspace's `XXA-feature-slug`-shaped naming convention, or whatever unambiguous identifier the requester actually gave you — a folder, an issue, a plan document). If the request could plausibly mean more than one feature, or names no feature at all, stop and ask a required clarifying question rather than guessing which one to build — this is this process's own first stop condition (`target feature does not resolve uniquely`, in the live-injected list above), not a generic best practice.

Once the target is resolved, load the **delivery-governance** meta-skill (`ai-orchestration:delivery-governance`) and read the target's current state — its README `## Status` block, or `.delivery-status.yaml` if the target lives under `product-knowledge/capabilities/`, or `process-state.yaml` if the conductor is installed and initialized against it. If the target has no recorded state yet, this is a fresh run and dispatch begins at this process's own `entry` (stage `planning`, step `gather_requirements`, per the live-injected definition above). If the target already has recorded state inside this process's own stage list, resume dispatch at that stage rather than restarting from `planning` — do not silently redo already-passed stages, and do not silently skip ahead past a stage whose own state does not show a passing result.

## Dispatch mechanics

For each stage in the live-injected `stages` list above, in order, starting from wherever target resolution above determined:

1. **Compose one dispatch prompt** for that stage. It must tell the dispatched subagent, explicitly: (a) the resolved target and a concise summary of what this run of `/develop` is building; (b) to use the `Skill` tool to invoke the stage's own plugin-qualified skill by name — `ai-orchestration:plan` for `planning`, `ai-orchestration:design` for `design`, `ai-orchestration:implementation` for `implementation`, `ai-orchestration:code-review` for `code_review`, `ai-orchestration:verification` for `verification`, `ai-orchestration:acceptance` for `acceptance`, `ai-orchestration:knowledge-maintenance` for `knowledge_maintenance` — and to follow that skill's own injected stage definition, playbook, bundled competencies, and meta-skill references exactly, the same way it would if a human had typed the matching slash command directly; (c) any evidence, residual risks, or open questions carried forward from prior stages in this same run (see Carrying context forward, below); (d) that its own job is this one stage only — it must not itself advance to another stage, must not report on a stage other than the one it was dispatched for, and must not guess an answer to a blocking or material-unknown question that arises during its own work, only surface it; and (e) to end its own turn with nothing except the structured report block defined in Structured stage result, below, filled in honestly — a subagent that reports `pass` it would not itself stand behind is worse than one that honestly reports `blocked`.

2. **Dispatch via the `Agent` tool, synchronously, one stage at a time — never in parallel and never in the background.** Set `run_in_background: false` and wait for that stage's result before composing the next dispatch; this process is sequential by its own nature (`design` cannot meaningfully start before `planning`'s requirements are accepted, and so on down the list). Use `subagent_type: general-purpose` (not one of the narrower role-persona agent types like `business-analyst` or `solution-architect`) — a single stage in this rulebook is not always one role's work, and a stage's own skill content already carries its own instructions for further, role-scoped sub-dispatch where that stage's own steps genuinely need it. This command dispatches at stage granularity only; any further fan-out into per-role subagents is that stage's own skill's business, not this command's.

3. **Read the structured report back skeptically, not mechanically.** A report is not "done" just because it contains the word `pass` — per the `reasoning` meta-skill's own self-critique discipline (referenced explicitly below), treat a stage result the same way you would treat any other handoff artifact: check that the evidence listed actually supports the claimed result, that no residual risk or open question was quietly dropped, and that a `pass` on a step whose own gate defaults to a numeric score (see Blind Re-Score, below) is not being accepted on a bare self-report.

## Carrying context forward

Do not let a passed stage's residual risks or notable decisions vanish once you move to the next dispatch. Before composing each subsequent stage's dispatch prompt, include a short running summary — one or two lines per prior stage — covering: which stage, its result, and any residual risks or carried-forward open items it reported. This is a direct, practical instance of `delivery-governance`'s own state-contract discipline applied inside a single `/develop` run rather than across separate sessions.

## Structured stage result

Require every dispatched stage subagent to end its turn with exactly this block, filled in for the stage it ran:

    ## Stage Result: <stage id, e.g. implementation>
    - Skill invoked: ai-orchestration:<skill name>
    - Final step reached: <step id, e.g. implementation_review>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list of what was produced and where it lives — do not accept "done" with no evidence list>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose, including anything that gave you pause>

If a dispatched subagent's final message does not contain this block, or contains a `Result` value outside the four listed, treat that the same as a `failure` result — do not interpret a missing or malformed report charitably.

## Deciding whether to advance

Do not advance to the next stage in the sequence until the current stage's own report is genuinely passing-shaped, and treat these rules as binding, not advisory:

1. **`pass`** — advance, carrying the stage's evidence forward per Carrying context forward above.
2. **`pass_with_risks`** — advance, but the residual risks listed must actually be carried into every later stage's dispatch prompt, not dropped once acknowledged once.
3. **`blocked`** — stop. Surface the blocking question(s) verbatim to whoever is running this process. Do not answer on their behalf and continue, and do not silently retry the same stage hoping for a different answer.
4. **`failure`** (including a missing or malformed report, per Structured stage result above) — stop. Report the failure and whatever evidence exists. Do not automatically retry the same stage — a retry is only appropriate after a human confirms the corrective action, and even then it is one retry with the failure's own specifics fed back into the new dispatch prompt, not a silent loop.

**Blind Re-Score applies after every one of this process's 7 stages, not selectively.** Confirmed directly: every one of `skills/plan/stage.yaml`, `design.stage.yaml`, `implementation.stage.yaml`, `code-review.stage.yaml`, `verification.stage.yaml`, `acceptance.stage.yaml`, and `knowledge-maintenance.stage.yaml` defines `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Before accepting any stage's `pass`/`pass_with_risks` as advance-worthy: check that stage's own `Blind Re-Score` field. If it reads `performed`, advance. If it reads `NOT performed`, do not silently advance on the bare self-report — either send the stage back to redo that step with the blind re-score genuinely run, or perform that pair of dispatches yourself before treating the stage as done. `not-applicable` is not a valid value for any of these seven stages given the gate defaults above.

**Stop conditions, applied concretely, not just quoted:**

- *Target feature does not resolve uniquely* — checked once, before the first dispatch.
- *Planning or design evidence is missing before implementation* — before dispatching `implementation`, confirm both `planning` and `design` reported `pass` or `pass_with_risks`.
- *Material unknown remains unanswered* — any stage report carrying a non-empty `Blocking Questions` list that was not itself resolved before that stage's own report was finalized triggers this.
- *Required manual approval is missing* — some stages have a hardcoded human checkpoint inside their own sequence (`design`'s `visual_design` step transitions to `stop_for_manual_approval` before `detailed_prototypes` may begin). If a stage's report shows it reached such a checkpoint, confirm the report also shows the approval was actually obtained, not silently assumed.

## Completion

Do not report the whole `/develop` run as `completed` until `knowledge_maintenance` (the last stage in the live-injected sequence above) itself reports `pass` or `pass_with_risks`, and until this process's own live-injected `completion.requires` list is genuinely satisfied, checked item by item: an acceptance result is actually recorded, the target's `process-state.yaml` is updated if the conductor is installed and initialized against this target (per `delivery-governance`'s own authority rules), and documentation validation evidence is recorded. Produce a final summary for whoever is running this process: every stage's result, its evidence, every residual risk still open at the end, and the explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — load for this command's own central job: deciding whether a dispatched stage's self-report is actually good enough to advance on, rather than mechanically pattern-matching the word "pass."
- **`ai-orchestration:delivery-governance`** — load for reading and writing the target's state contract at the start of this run and at every stage transition, and for the Blind Re-Score practice this process's own gate defaults make mandatory at every one of its 7 stages.

## Instructions

1. Resolve the target and its current recorded state before dispatching anything.
2. Starting from the correct entry point, dispatch each stage in the live-injected sequence above as one synchronous `Agent`-tool call, and require the Structured stage result block back.
3. After each dispatch, apply Deciding whether to advance in full — including the Blind Re-Score check.
4. If a stage reports `blocked`, or its report is malformed/missing (treated as `failure`), stop immediately and surface exactly what is blocking.
5. If a stage reports `failure` for a reason a human confirms is correctable, retry that one stage once, with the failure's specifics fed into the new dispatch prompt.
6. Once `knowledge_maintenance` passes, verify `completion.requires` item by item before reporting the run `completed`.
7. If you are re-reading this command after `commands/develop.process.yaml` changed, trust what you just read above over any memory of a previous run.
