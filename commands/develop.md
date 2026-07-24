---
description: Run one feature target through the full SDLC as individually dispatched worker actions — planning through design, implementation, code review, verification, acceptance, knowledge maintenance, and a closing process retrospective — orchestrated in-session by the delivery-lead persona with evidence verification at every checkpoint. Not for a single-action request ("just review this diff" — invoke that action's own skill directly).
argument-hint: [feature target or description]
---

# Develop

The Development process runs one feature target through the full SDLC as a flat sequence of worker-action dispatches — one `Agent`-tool call per unit of work, each with the named persona that owns it — under a single orchestrating voice: this session, wearing the delivery-lead persona injected below. There is no separately dispatched gate reviewer and no per-stage mega-dispatch; at every checkpoint this session verifies evidence itself, in-session, and the human talks to exactly one orchestrator.

The exact action sequence, checkpoint positions, completion criteria, and stop conditions are read live from `commands/develop.process.yaml` every time this command runs. The orchestrating persona — including the gate-decision discipline, the bounded human-escalation rules, and the run-journal duty — is read live from `agents/delivery-lead.md`. This command deliberately does not use a shared per-stage orchestrator conduct file — that model was retired when every command moved to flattened per-action dispatch; everything this command needs is defined here, in the two live injections, and in the `ai-orchestration:evidence-verification` skill loaded at checkpoints. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/develop.process.yaml"`

## Delivery-lead persona (live) — this session's own conduct for the whole run

!`cat "${CLAUDE_PLUGIN_ROOT}/agents/delivery-lead.md"`

## Resolving the target

Before dispatching anything: resolve exactly one feature target this run is about (matching this workspace's feature-slug naming convention, or whatever unambiguous identifier the requester actually gave you). If the request could plausibly mean more than one feature, or names no feature at all, stop and ask. If the target turns out to be larger than one run can meaningfully cover, stop and ask how to split it — never silently narrow scope.

Once resolved, load **`ai-orchestration:delivery-governance`** and read the target's current state (README `## Status` block, `.delivery-status.yaml`, or `process-state.yaml`). No recorded state: begin at the process's own `entry` action. Existing state: resume at the recorded position — never restart from the beginning and never skip past a stretch whose own state does not show a passing result.

Then open this run's journal: one file for this run under this workspace's run-log directory (`.agent/runs/`), appended to live per the persona's Run Journal duty — one line per dispatch, checkpoint decision, and human escalation, written as they happen, not reconstructed at the end.

## Dispatch mechanics — one action at a time

For each `action` entry in the live-injected sequence, in order (skipping only what its own `applicability` line genuinely excuses, with every skip recorded at the next checkpoint):

1. Compose one dispatch prompt: the resolved target and its context locations; the instruction to load the action's own skill (`ai-orchestration:<skill>` from the sequence entry) **passing the action id and target as its arguments** (e.g. invoke `ai-orchestration:implement-slice` with arguments `backend_implementation <target>` — merged skills parameterize on the action id); the action's required inputs and required outputs **quoted verbatim from that action's rulebook entry** (the step matching the action id in its stage's `stage.yaml`); any `supporting_roles` named as supporting lenses; and only the context this action genuinely needs — not the whole run's history.
2. Dispatch it as one synchronous `Agent`-tool call with `subagent_type` set to the sequence entry's `role` — the named persona, never `general-purpose`.
3. Require the Structured action result block (below) back, and read it skeptically: every required output must name a real location; spot-check that the artifacts actually exist rather than trusting the self-report alone.
4. Append the journal line, then proceed — to the next action, or into a checkpoint.

**Structured action result** — every dispatch prompt must require this back, and a missing or malformed block is treated as `failure`:

    - Action: <action id>
    - Role: <subagent_type>
    - Result: pass | pass_with_risks | blocked | failure
    - Outputs: <each required output and the location where it now exists>
    - Blocking Questions: [] or ["question", ...]
    - Evidence notes: <what was actually run/observed, or explicitly not run and why>

A report with a non-empty `Blocking Questions` list is `blocked` regardless of its `Result` field: relay the question to the human verbatim, record the answer in the journal, and re-dispatch or route per the answer. Never answer on the requester's behalf.

## Checkpoints — in-session, never dispatched

At each `checkpoint` entry in the sequence, load **`ai-orchestration:evidence-verification`** and follow it in-session as the delivery-lead — the mechanical outputs-exist check, then the factual criteria read, then the transition decision routed per that skill's own transcribed routing table. Do not dispatch a gate subagent, and do not re-derive gate or routing logic from memory. Two checkpoints are productive, per that skill's own table: `delivery_slice` (this session defines the smallest useful implementation slice, stop conditions, and readiness) and `kickoff_readiness` (prerequisites, validation gate, stop conditions, and the task distribution that decides parallel dispatch). Journal every checkpoint decision as it is made.

## Parallel implementation tracks

When the `kickoff_readiness` task distribution marks the `parallel_group` tracks genuinely independent — per the independence test in **`ai-orchestration:parallel-tracks`**, loaded at that checkpoint — dispatch them as simultaneous `Agent`-tool calls in isolated git worktrees, and apply that skill's merge-back and cleanup flow when both report. Interface-coupled tracks stay sequential, contract-owning track first. Never parallelize because the tracks merely look separate; the distribution's independence finding is the evidence.

## Stop conditions, applied concretely

- *Target does not resolve uniquely* / *target too large without an approved split* — checked once, before the first dispatch.
- *Planning or design evidence missing before implementation* — at `kickoff_readiness`, confirm the planning and design stretches' checkpoints genuinely passed.
- *Unresolved business-rule conflict* — a requirement conflicting with an existing business rule or decision stops the run at the planning stretch; the conflict is the open question.
- *The ADR gate* — when the change implies a system-wide decision (architecture change, migration, cross-cutting concern), `technical_design` must not begin until an Architecture Decision Record's lifecycle status has genuinely flipped to Approved: verify by reading the ADR file itself, never a self-report, and carry the ADR's path and Approved status in every dispatch prompt from that point on. `technical_design`'s own `stop_condition` in `develop.process.yaml` spells out exactly how to produce it — dispatch `write-document` (`doctype: adr`, `mode: create`), then an ordinary `evidence-verification` pass before filing it as Approved.
- *Material unknown remains unanswered* — any result carrying an unresolved blocking question.
- *Required manual approval missing* — `visual_design` ends at a mandatory hold: the human's recorded approval, not the passing result, is what allows `detailed_prototypes` to be dispatched. Confirm the approval was actually obtained, never silently assumed.

## Completion

Do not report the run `completed` until the live-injected `completion.requires` is satisfied item by item — including the conditional items (manifest validation only when manifests actually changed; vector refresh evidence only when meaningful docs actually changed), the terminal ordering (`record_outcome` after knowledge maintenance, `process_retrospective` closing the run), and the run journal genuinely existing. Then produce the final summary: every action's result and evidence, every checkpoint decision, every residual risk still open, the retrospective's proposals and the human's decisions on them, and the explicit completion status.

## Meta-skill references

- **`ai-orchestration:evidence-verification`** — loaded at every checkpoint; owns the gate procedure and the routing table.
- **`ai-orchestration:delivery-governance`** — the state contract read at target resolution and updated at every transition.
- **`ai-orchestration:parallel-tracks`** — loaded at `kickoff_readiness`; owns the independence test and worktree dispatch mechanics.
- **`ai-orchestration:reasoning`** — for the materiality discipline behind every escalation and the self-critique pass before declaring the run complete.

## Instructions

1. Resolve the target, read its recorded state, and open the run journal before dispatching anything.
2. Dispatch each action in the live-injected sequence per the Dispatch mechanics above — named `subagent_type`, one action at a time, Structured action result required back.
3. At each checkpoint, load `ai-orchestration:evidence-verification` and run it in-session; journal the decision; route per its table.
4. At `kickoff_readiness`, produce the task distribution and apply the parallel-dispatch rule to the implementation tracks.
5. Stop immediately on `blocked` or `failure` routing that requires the human; relay questions verbatim; retry a `failure` once only after human confirmation.
6. Enforce the ADR gate and the visual-design manual approval as hard preconditions, verified from files, never from self-reports.
7. After `record_maintenance_evidence`, dispatch `record_outcome`, then `process_retrospective`; put the retrospective's proposals to the human and record each decision.
8. Verify `completion.requires` item by item before reporting the run `completed`.
9. If you are re-reading this command after `commands/develop.process.yaml` or `agents/delivery-lead.md` changed, trust what you just read above over any memory of a previous run.
