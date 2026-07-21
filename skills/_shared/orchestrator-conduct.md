# Process Orchestrator Conduct (shared)

This file is live-injected by every process-orchestrator command in this plugin (`/develop`, `/fix-bug`, `/discover`, `/document`, `/verify`, `/knowledge-update`, `/architecture-change`, `/incident-response`). It defines the dispatch mechanics, the structured reporting contract, and the advancement rules those eight commands share — written once here so they stay identical by construction rather than by eight separate hand-maintained copies drifting apart. A command's own file states only what's genuinely specific to its process: target resolution, its own stop conditions, its own completion criteria, and any true special-case mechanics (a conditional stage, a step-scoped dispatch, an extra approval gate). Everything else is this file.

## Stage-to-skill mapping

For each stage id in a command's own live-injected `stages` list, invoke that stage's plugin-qualified skill via the `Skill` tool. The mapping is mechanical and uniform across this whole plugin — replace every underscore in the stage id with a hyphen and prefix `ai-orchestration:`. For example: `planning` → `ai-orchestration:plan` (the one exception — the stage id and skill name diverge here for readability, not by rule), `design` → `ai-orchestration:design`, `implementation` → `ai-orchestration:implementation`, `code_review` → `ai-orchestration:code-review`, `verification` → `ai-orchestration:verification`, `acceptance` → `ai-orchestration:acceptance`, `knowledge_maintenance` → `ai-orchestration:knowledge-maintenance`, `debugging` → `ai-orchestration:debugging`, `documentation` → `ai-orchestration:documentation`, `adr_drafting` → `ai-orchestration:adr-drafting`, `incident` → `ai-orchestration:incident`. No command needs to restate this mapping stage by stage; if a stage id doesn't fit the rule, the command's own text says so explicitly (only `planning` does not).

## Dispatch mechanics

For each stage that is actually in scope, in order:

1. **Compose one dispatch prompt** telling the subagent, explicitly: (a) the resolved target and a concise summary of what this run is doing; (b) to use the `Skill` tool to invoke that stage's own plugin-qualified skill (per the mapping above) and follow its injected content exactly — the same way it would if a human had typed the matching command directly; (c) any evidence, residual risks, or open questions carried forward from prior stages in this same run — a short running summary, one or two lines per prior stage, so a passed stage's residual risks or notable decisions don't vanish once the run moves on; (d) that its own job is this one stage only — it must not itself advance to another stage, must not report on a stage other than the one it was dispatched for, and must not guess an answer to a blocking or material-unknown question that arises during its own work, only surface it; and (e) to end its own turn with nothing except the Structured stage result block below, filled in honestly — a subagent that reports `pass` it would not itself stand behind is worse than one that honestly reports `blocked`.
2. **Dispatch via the `Agent` tool, synchronously, one stage at a time — never in parallel and never in the background.** Set `run_in_background: false` and wait for that stage's result before composing the next dispatch. Use `subagent_type: general-purpose` (not a narrower role-persona type) — a single stage is not always one role's work, and a stage's own skill content already carries its own instructions for further, role-scoped sub-dispatch where its own steps genuinely need it. A process-orchestrator command dispatches at stage granularity only; any further fan-out into per-role subagents is that stage's own skill's business.
3. **Read the structured report back skeptically, not mechanically.** A report is not "done" just because it contains the word `pass` — check that the evidence listed actually supports the claimed result, that no residual risk or open question was quietly dropped, and that a `pass` on a stage whose own gate defaults to a numeric score is not being accepted on a bare self-report (see Blind Re-Score, below).

## Structured stage result

Require every dispatched stage subagent to end its turn with exactly this block, filled in for the stage it ran:

    ## Stage Result: <stage id, e.g. implementation>
    - Skill invoked: ai-orchestration:<skill name>
    - Final step reached: <step id>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list of what was produced and where it lives — do not accept "done" with no evidence list>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose, including anything that gave you pause>

If a dispatched subagent's final message does not contain this block, or contains a `Result` value outside the four listed, treat that the same as a `failure` result — do not interpret a missing or malformed report charitably.

## Deciding whether to advance

Do not advance until the current stage's own report is genuinely passing-shaped. These rules are binding, not advisory, for every process-orchestrator command in this plugin:

1. **`pass`** — advance, carrying the stage's evidence forward into the next dispatch's running summary.
2. **`pass_with_risks`** — advance, but the residual risks listed must actually be carried into every later stage's dispatch prompt, not dropped once acknowledged once. A `pass_with_risks` that never gets mentioned again by the time the process reaches its final stage is the residual-risk record failing at exactly the moment it matters most.
3. **`blocked`** — stop. Surface the blocking question(s) verbatim to whoever is running this process. Do not answer on their behalf and continue, and do not silently retry the same stage hoping for a different answer.
4. **`failure`** (including a missing or malformed report, per Structured stage result above) — stop. Report the failure and whatever evidence exists. Do not automatically retry the same stage — a retry is only appropriate after a human confirms the corrective action, and even then it is one retry with the failure's own specifics fed back into the new dispatch prompt, not a silent loop.

## Blind Re-Score

Every stage skill in this plugin defines `gate_defaults: { minimum_score: 80, preferred_score: 90 }` in its own `stage.yaml` — the same scored-gate shape `ai-orchestration:delivery-governance`'s own Blind Re-Score practice requires an independent, role-split re-score for before a `pass`-shaped transition is treated as final. Before accepting any stage's `pass`/`pass_with_risks` as advance-worthy: check that stage's own `Blind Re-Score` field. If it reads `performed`, advance. If it reads `NOT performed`, do not silently advance on the bare self-report — either send the stage back to redo that step with the blind re-score genuinely run (a findings-only role-matched `Agent` dispatch, then a separate `team-lead`-role `Agent` dispatch given only those findings, per `delivery-governance`'s own worked mechanism), or perform that pair of dispatches yourself before treating the stage as done. `not-applicable` is not a valid value for any stage this plugin defines a numeric gate for — treat it as a report you cannot trust at face value and ask the dispatched subagent to correct it. A command's own text names exactly which stages are in scope for this check on that run — this file only states the rule, not the per-command list.

## Re-reading this file

If you are re-reading a process-orchestrator command after this file changed, trust what you just read here over any memory of a previous run — this is always the current source of truth for dispatch mechanics, the reporting contract, and advancement rules shared across every process-orchestrator command in this plugin.
