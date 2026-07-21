---
description: Handle an active production incident right now — severity assessment, immediate mitigation, demonstrated root cause, mandatory knowledge closure. Not for a bug found in testing or a defect with no live production impact (use /fix-bug instead).
argument-hint: [observed incident symptom]
---

# Incident Response

Incident Response is the thinnest process command in this plugin, deliberately: its own process definition lists exactly one stage (`incident`), not several. Where every other command in this plugin exists to sequence multiple stage skills and decide when to advance between them, this one exists to wrap a single stage skill with process-level completion accounting an incident specifically needs — severity and blast radius, immediate mitigation, a demonstrated (not speculative) root cause, and a mandatory knowledge-closure record before the incident can be treated as closed.

A note on names: this command (`/incident-response`, the **process**) is not the same thing as `ai-orchestration:incident` (the **stage**) it dispatches. They are named differently specifically to avoid the collision — this plugin already has a stage skill at `skills/incident/`.

The exact entry point, completion criteria, and stop conditions are read live from `commands/incident-response.process.yaml` every time this command runs. Dispatch mechanics, the structured reporting contract, and advancement rules that every other process-orchestrator command shares are defined in `skills/_shared/orchestrator-conduct.md`, injected below — but this process has only one stage to dispatch, so most of that shared file's "for each stage in order" framing collapses to a single dispatch here; the part of the shared file that fully applies is the Structured stage result contract and the Blind Re-Score practice. Follow both exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/commands/incident-response.process.yaml"`

## Orchestrator conduct (shared, live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/orchestrator-conduct.md"`

## What this command does not replace

This command does not consult `manifests/process.manifest.yaml` at runtime — this command's own `description` above plus explicit `/incident-response` invocation is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one observable symptom this incident is about (this process's own stop condition — *incident report does not resolve to an observable symptom* — is the incident-specific version of every other process's target-resolution stop condition, phrased around what an incident actually is: something observed, not something merely suspected). Load **`ai-orchestration:delivery-governance`** and read the target's current state; this process's own `entry` is stage `incident`, step `severity_classification`.

## The one dispatch, and its four-item completion check

This process has exactly one stage to dispatch, but it is not a single fire-and-forget call — an incident's own steps (severity classification, mitigation, root-cause analysis, knowledge closure, per `ai-orchestration:incident`'s own injected stage definition) are sequential within that one stage, and this process's own completion criteria check each of them independently rather than trusting one final self-report to cover all four. The dispatch prompt must tell the subagent: its job is the full `incident` stage, since that is this process's only stage — unlike every other command in this plugin, there is no "next stage" to withhold context from — and to follow `ai-orchestration:incident`'s own hard sequencing rule that mitigation must not proceed without a recorded severity classification first. Read the report back checking each of this process's four completion requirements independently (Completion, below) rather than accepting a single `pass` as proof all four were genuinely satisfied — a report that says `pass` but only actually demonstrates mitigation, with severity classification asserted rather than recorded, does not clear this process's own bar.

There is no "next stage" to advance to in this process — `incident` is both the first and last stage. `pass` or `pass_with_risks` moves directly to Completion below, but only after the four-item evidence check above.

## Stop conditions, applied concretely

- *Incident report does not resolve to an observable symptom* — checked once, before the first dispatch.
- *Mitigation is applied without a recorded severity classification* — checked inside the dispatched stage's own sequencing, but this command's own report review should independently confirm the order was respected, not just that both eventually happened.
- *Root cause is speculative, not demonstrated* — the same bar `/fix-bug` applies to `debugging`, here applied to `incident`'s own root-cause step.
- *The incident is closed (or a manual approval to close is requested) while knowledge_closure has not produced its required output* — do not treat this process as reaching Completion, and do not forward a close-approval request, until `knowledge-closure.md` genuinely exists.

**Blind Re-Score applies to this process's one stage the same as every other.** `skills/incident/stage.yaml` defines `gate_defaults: { minimum_score: 80, preferred_score: 90 }` — check the `Blind Re-Score` field per the shared practice above before accepting `pass`/`pass_with_risks`.

## Completion

Do not report this run `completed` until this process's own `completion.requires` is satisfied, checked as four separate items, not inferred from one `pass`: severity level and blast radius recorded; immediate mitigation evidence recorded; demonstrated root cause recorded; `knowledge-closure.md` recording a real knowledge-artifact edit or an explicit no-change-needed justification. Produce a final summary naming each of these four explicitly, plus any residual risk still open and the explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for judging whether a claimed root cause is genuinely demonstrated versus merely plausible, and the self-critique pass before declaring the incident closed.
- **`ai-orchestration:delivery-governance`** — for the state contract and the Blind Re-Score practice.

## Instructions

1. Resolve the target's observable symptom before dispatching anything.
2. Dispatch the `incident` stage as one synchronous `Agent`-tool call, requiring the Structured stage result block back.
3. Check the report against all four completion items independently, plus the Blind Re-Score field, before treating the run as done.
4. Stop immediately on `blocked` or `failure`, including an evidence-incomplete report.
5. Do not report the run `completed`, and do not forward any close-approval request, until `knowledge-closure.md` genuinely exists per the stop condition above.
6. If you are re-reading this command after `commands/incident-response.process.yaml` changed, trust what you just read above over memory of a previous run.
