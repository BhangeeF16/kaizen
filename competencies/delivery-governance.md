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

**The practice respects the same role split the gate itself defines — don't collapse it into one agent.** `code-review.stage.yaml` (and every other scored gate) does not give one role the whole job: `code_reviewer` (`diff_review`) owns findings only — correctness, simplification/reuse/efficiency, flagged security patterns — and its own `must_not_own` list (`execution-role.manifest.yaml`) explicitly excludes "final accept/reject authority." The gate score, the transition decision, and the residual risk statement belong to `team_lead` alone (`review_disposition`; `team_lead`'s `required_evidence` is literally `gate score`, `transition decision`, `residual risk statement`). A blind re-score must mirror this: dispatch a `code_reviewer`-role agent (via the `Agent` tool's `code-reviewer` subagent type) for findings, then separately dispatch a `team_lead`-role agent (the `Agent` tool's `team-lead` subagent type — this is a dispatchable agent, not a competency file of its own; `team_lead` reads `delivery_governance` along with `architecture`/`testing`/`documentation` per `execution-role.manifest.yaml`) with only those findings — not the diff, not the original self-report — to independently produce the score, transition decision, and residual risk statement. Collapsing both jobs into a single agent (as an earlier draft of this practice did, corrected during Milestone 4's own execution — see below) risks exactly the boundary violation the role split exists to prevent: a reviewer asserting accept/reject authority it doesn't own.

Give neither agent the original self-reported score or reasoning, and tell both explicitly not to read whatever record holds the original self-report (an ExecPlan's Progress/Outcomes section, a `result.json`, a README `## Status` block) — reading it defeats the exercise. Ask the `code_reviewer` agent to independently verify what it can (rerun the commands, check the files exist and do what they claim, don't take a written claim on faith). Record the `team_lead` agent's score and transition decision side by side with whatever the original self-report implied, and check the *real* gate's `transition_defaults` for both — two different scores can still route to the same next stage (`on_pass` and `on_pass_with_risks` both advance to `verification`/`test_evidence_review` in `code-review.stage.yaml`), so "the scores differ" is not itself proof the transition decision would have changed; check the actual destination, not just the number.

If the blind `team_lead` score's transition decision genuinely differs from what the original self-report produced, do not silently keep the more favorable one. Route to `on_material_unknown` or hold for manual review — the divergence itself is the signal this practice exists to surface. Even when the destination doesn't change, a required residual risk statement that the original self-report never produced is itself a finding worth recording, not a null result.

**Worked example, not hypothetical.** `2026-07-18-quick-wins-remediation.md`'s Milestone 4 (minimal backend CI) was self-reported as done, with its own Outcomes section claiming end-to-end verification. A blind re-score (2026-07-19, `2026-07-18-closed-loop-observability.md` Milestone 4): a `code-reviewer` agent, given only the two real commits and current repo state and forbidden from reading the exec plan, independently reran the workflow's exact commands (421/421 tests passing locally) and also checked, from git history alone, whether the work had ever reached the remote it claims to run CI against — it hadn't; the commits existed only on a local branch, never pushed, no PR, so the workflow had never once executed in GitHub Actions, the one environment the milestone's own stated goal depended on. A separate `team-lead` agent, given only those findings (not the diff, not any score) and asked to do only what `team_lead` owns, scored it 83/100, `on_pass_with_risks` — which, per `code-review.stage.yaml`'s real `transition_defaults`, routes to the *same* next step (`verification`/`test_evidence_review`) as a clean `on_pass` would have. The number differed from a same-agent first attempt (78, which had incorrectly also claimed `on_score_below_minimum` — an accept/reject call outside `code_reviewer`'s own remit), but the properly-role-scoped official result did not actually redirect the transition. What it did produce, that the original self-report never did, was a mandatory, explicit residual risk statement naming exactly the live gap (never run in the real target environment) and the concrete action that resolves it (push, open the PR, confirm a green run) — the actual value this practice delivered here wasn't a different destination, it was forcing an accountability artifact into existence that a "done, closed" checkbox had let go unsaid. Full comparison recorded in that plan's Progress section.

## Validation Evidence

- `orchestrate state check --target <path>` exits 0 (no drift).
- Every accepted transition has a corresponding line in the append-only journal (`<workspace>/.agent/runs/journal.jsonl`).
- The README `## Status` block matches the exact contract below.
- For any step whose transition is decided by a numeric score, a blind re-score has been run through the same role split the gate itself defines (findings from the role that owns findings, score/decision/residual-risk from the role that owns the disposition — never both from one agent), and the result — score, transition decision, and residual risk statement — is recorded somewhere a future reader can audit without re-doing the exercise, before the transition is treated as final.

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

**The `product-knowledge/capabilities/` exception.** `product-knowledge/CLAUDE.md` declares that repository independent of any cross-repo orchestration, process, stage, or execution-role vocabulary — it describes only its own product content. A README `## Status` block using words like `Stage`, `Step`, and `Role` is itself orchestration vocabulary, so for any target under `product-knowledge/capabilities/`, the six fields described above (`stage`, `step`, `role`, `result`, `blocking_questions`, `last_updated`, plus the optional free prose, spelled `notes`) live in a sidecar file named `.delivery-status.yaml`, sitting next to that target's `README.md`, using lowercase `snake_case` keys instead of the bold-labeled bullets — never inline in the README's canonical prose. `product-knowledge/capabilities/accounting/.delivery-status.yaml` is the reference example. Targets outside `product-knowledge/` keep today's inline `## Status` block convention unchanged.

This exception is documentation-only today: `tooling/orchestrate/src/orchestrate/checkpoint.py` (`read_state`/`write_state`) has no awareness of it and unconditionally reads and writes `target_dir / "README.md"`'s `## Status` block for whatever target directory it is pointed at. No `process-state.yaml` exists anywhere under `product-knowledge/` today (confirmed by search), so the conductor has never actually been initialized against a `product-knowledge/capabilities/` target and nothing is silently broken yet — but running `orchestrate init`, `transition`, or `run-step` against one would recreate an inline `## Status` block in that target's README, undoing this exception. Do not run those commands against a `product-knowledge/capabilities/` target until `checkpoint.py` is taught this exception (or the conductor is retired in favor of native hooks, which `2026-07-18-ai-orchestration-plugin-conversion.md`'s later milestones already plan to do) — whoever does either should carry this sidecar rule forward.
