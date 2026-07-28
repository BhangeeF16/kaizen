---
description: Gather or refine requirements, and optionally a technical design, WITHOUT entering implementation — "scope this out", "what would it take to build X" — as individually dispatched worker actions orchestrated in-session by the delivery-lead persona, ending with an offer to continue into /develop. Not for once implementation is meant to actually happen (use /develop instead).
argument-hint: [target to scope out]
---

# Discover

Discovery runs the same planning stretch `/develop` starts with — the same action skills, the same personas, the same checkpoint — and then decides, explicitly, whether a design pass is actually in scope. It never crosses into implementation: a discovery run's natural ending is recorded findings plus an offer to continue into `/develop`, which resumes from the recorded state without repeating any of this work.

The exact action sequence, the conditional-design rule, completion criteria, and stop conditions are read live from `commands/discover.process.yaml`. The orchestrating persona is read live from `agents/delivery-lead.md`. Dispatch mechanics, the Structured action result contract, journal duty, and checkpoint handling are identical to `/develop`'s and are not restated here. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/discover.process.yaml"`

## Delivery-lead persona (live) — this session's own conduct for the whole run

!`cat "${CLAUDE_PLUGIN_ROOT}/agents/delivery-lead.md"`

## Resolving the target

Before dispatching anything: resolve exactly one target (this process's own stop conditions include *target does not resolve uniquely*, *business outcome is unclear*, and *target ownership is unclear* — any one is a reason to stop and ask, not guess). Load **`kaizen:delivery-governance`** and read the run's current state (`.kaizen/runs/<run-id>/run.yaml`), running `kaizen.py run init` if none exists yet; then open this run's journal at `.kaizen/runs/<run-id>/journal.md`.

## The design-in-scope decision — this command's central departure

At the `planning_review` checkpoint, decide explicitly (and record, in the journal and the running summary) whether the request actually calls for a design pass, or whether requirements alone answer what was asked. The live-injected `design_scope` note governs this decision; when genuinely unsure, apply the `kaizen:reasoning` materiality discipline rather than silently defaulting either way. Every dispatch in a discovery run additionally tells the subagent this is a discovery-only run — the dispatched action must not assume implementation follows immediately.

## Completion, and the continuation offer

Do not report the run `completed` until the live-injected `completion.requires` is satisfied item by item — planning evidence; design evidence when design was in scope; open questions recorded explicitly even if empty; the design-in-scope decision recorded whichever way it went; and the run journal genuinely existing. Then produce the final summary — which actions actually ran and why, each result and evidence, every open question — and make the continuation offer per the live-injected `continuation` note: if the findings warrant building, `/develop <target>` picks up from the recorded state. Offer it; never auto-start it.

## Meta-skill references

- **`kaizen:evidence-verification`** — loaded at the checkpoints; owns the gate procedure and routing.
- **`kaizen:delivery-governance`** — the state contract read at target resolution and updated at every transition.
- **`kaizen:reasoning`** — for the design-in-scope judgment call and the self-critique pass before declaring the run complete.

## Instructions

1. Resolve the target, read its recorded state, and open the run journal before dispatching anything.
2. Dispatch the planning-stretch actions per the live-injected sequence, telling each this is a discovery-only run.
3. At `planning_review`, run the checkpoint in-session and make the design-in-scope decision explicitly; record it.
4. Dispatch the design-stretch actions only when the decision says design is in scope, honoring the visual-design manual-approval hold and the ADR stop condition exactly as `/develop` does; close the stretch at the `design_review` checkpoint.
5. Verify `completion.requires` item by item, then summarize and make the `/develop` continuation offer.
6. If you are re-reading this command after `commands/discover.process.yaml` changed, trust what you just read above over memory of a previous run.
