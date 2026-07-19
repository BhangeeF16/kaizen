---
name: delivery-governance
description: Use for the state contract of a delivery target — the README `## Status` block format, `process-state.yaml`, and the transition journal. Trigger whenever a stage/step/role/result is read from or written to a target, whenever a transition is about to be recorded, or whenever `orchestrate state`/`transition`/`init` is invoked or would be invoked if installed.
---

# Delivery Governance Competency

Use this competency whenever you need to read or change a delivery target's state: its current stage, step, role, and result, its blocking questions, and the history of how it got there. A "target" is a directory (a capability folder, a feature folder) whose `README.md` carries a `## Status` block.

## When To Load

Load this for:

- Reading a target's current stage/step/role/result before doing any stage work.
- Recording the result of a step (pass, pass_with_risks, blocked, failure, and so on) and deciding where that routes next.
- Investigating whether a target's two state records (the README block and `process-state.yaml`) agree.
- Any question about how state is written, who owns it, or what "authoritative" means here.
- Deciding whether a step's self-reported numeric score is trustworthy enough to finalize a transition, before that transition is recorded — see Blind Re-Score below.

## Required Context

- The target's `README.md` — specifically its `## Status` section.
- The target's `process-state.yaml`, when the conductor (`ai-orchestration/tooling/orchestrate/`) has been installed and initialized against this target.
- The process and stage the target is running (`manifests/process.manifest.yaml`, `manifests/stage.manifest.yaml`, the relevant `processes/*.process.yaml` and `stages/*.stage.yaml`).

## Source Paths To Inspect

- `$root/manifests/process.manifest.yaml` — `state_rules.schema_owner` names the schema that defines the shape of `process-state.yaml` (the conductor's `process-state.schema.json` once installed).
- The target's own `README.md` and, when present, its `process-state.yaml`.
- `$root/tooling/orchestrate/` — the conductor package, when present on this machine.

## Questions To Challenge

- Is `process-state.yaml` authoritative here, or is this a conductor-less environment where the README block is the only record?
- Did the last change to either record go through `orchestrate transition`, or was it hand-edited?
- Do the two records actually agree — same stage, same step, same role, same result?
- Is every blocking question either answered or still genuinely open — never silently dropped?
- Has this step's numeric score been independently blind re-scored, or is the transition about to be finalized on the self-report alone?

## Common Failure Modes

- Hand-editing `process-state.yaml` or the README `## Status` block directly instead of running `orchestrate transition`.
- Advancing a stage/step without evidence, or with unanswered blocking questions.
- Letting the README block and `process-state.yaml` drift out of agreement.
- Treating a self-reported score as the gate result instead of the deterministic gate evaluation.

## Blind Re-Score

Every gate that routes on a numeric score (`code_review`, `verification`, and any other stage whose `gate_defaults` define `minimum_score`/`preferred_score`) is only ever fed a self-report today: the same agent that did the work also grades it, and the only independent check most of this workspace's tooling performs is whether a named evidence file exists on disk — never whether the score itself is honest. A self-report that passed every check available to it can still be wrong; the fix is not to trust it harder, it's to check it against a second, independent opinion before the transition is treated as final.

**The practice.** Before recording a step's score as final, dispatch a second agent — via the `Agent` tool — with only the evidence the step actually produced (the diff, the test output, the files themselves) and a copy of the same gate criteria. Do not give it the original agent's self-reported score or its reasoning; the whole point is that it reaches its own conclusion without anchoring on the first one. Explicitly tell it not to read whatever record holds the original self-report (an ExecPlan's Progress/Outcomes section, a `result.json`, a README `## Status` block) — reading it defeats the exercise. Ask it to independently verify what it can (rerun the commands, check the files exist and do what they claim, don't take a written claim on faith), and to produce its own score and transition decision using the gate's own bands. Record both scores side by side, the gap between them, and — this is the part that matters — whether that gap would have changed the transition decision (one score above `minimum_score` and one below is a materially different outcome, not a rounding difference).

If the two scores diverge enough to change the transition decision, do not silently keep the higher one. Route to `on_material_unknown` or hold for manual review rather than finalizing on the self-report — the divergence itself is the signal this practice exists to surface.

**Worked example, not hypothetical.** `2026-07-18-quick-wins-remediation.md`'s Milestone 4 (minimal backend CI) was self-reported as done, with its own Outcomes section claiming end-to-end verification. A blind re-score (2026-07-19, `2026-07-18-closed-loop-observability.md` Milestone 4) — a fresh code-reviewer agent, given only the two real commits and the current repo state, explicitly forbidden from reading the exec plan itself — independently reran the workflow's exact commands (421/421 tests passing locally) but also checked, from git history alone, whether the work had ever been pushed to the remote it claims to run CI against. It hadn't: the commits existed only on a local branch, so the workflow had never actually executed in GitHub Actions — the one environment the milestone's own stated goal and its own written acceptance criterion required. Scored 78/100 (`on_score_below_minimum`) against an original self-report that had been marked complete and closed. Full comparison recorded in that plan's Progress section.

## Validation Evidence

- `orchestrate state check --target <path>` exits 0 (no drift).
- Every accepted transition has a corresponding line in the append-only journal (`<workspace>/.agent/runs/journal.jsonl`).
- The README `## Status` block matches the exact contract below.
- For any step whose transition is decided by a numeric score, a blind re-score has been run and both scores — with the gap and whether it would have changed the decision — are recorded somewhere a future reader can audit without re-doing the exercise, before the transition is treated as final.

## Related Stages

- Every stage: state is read at entry and written at every transition, regardless of which stage is running.

## The State Contract

**The README `## Status` block.** The block starts at the `## Status` heading and ends just before the next `##` heading. It contains exactly six bold-labeled bullets, in this order:

    ## Status

    - **Stage:** design
    - **Step:** finalize_promoted_knowledge
    - **Role:** solution_architect
    - **Result:** pass
    - **Blocking Questions:** []
    - **Last Updated:** 2026-07-14

    `pass`: this `knowledge_update` run is finalized. [optional free prose paragraph explaining the result]

`Blocking Questions` is a YAML-style inline list: `[]` when empty, or `["question text", ...]` when not. After the six bullets, an optional free prose paragraph may explain the current result; when present it is preserved verbatim across writes that don't touch it.

**Authority.** Where the conductor (`ai-orchestration/tooling/orchestrate/`) is installed and initialized against a target, `process-state.yaml` is the authoritative record and the README `## Status` block is a *generated projection* the conductor renders from it — kept so humans and conductor-less sessions can read state in place, but never hand-edited. Every transition is appended to the journal. Because one command writes both records from the same data, the two records cannot disagree; `orchestrate state check` exists as a tripwire against out-of-band edits, not as a routine drift-resolution step.

**Transitional rule.** Until the conductor is installed on a given machine or the target hasn't been initialized with it, update both the README block and `process-state.yaml` (when one exists) together, in the same change, by hand — following the exact format above.
