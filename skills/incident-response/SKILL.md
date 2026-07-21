---
name: incident-response
description: "Use when production is actually down or degraded right now — 'we have an incident', 'production is broken', 'users are seeing errors in prod', an active alert needing severity assessment and immediate mitigation. This is the Incident Response process orchestrator — distinct from `ai-orchestration:incident` (the STAGE skill it wraps, its only stage) and from `ai-orchestration:fix-bug` (an ordinary defect with no active production impact). Do not use for a bug found in testing or a defect with no live production impact — use `ai-orchestration:fix-bug` instead; this process is specifically for active incidents."
---

# Incident Response

Incident Response is the thinnest process orchestrator in this plugin, deliberately: its own process definition lists exactly one stage (`incident`), not several. Where every other orchestrator in this plugin exists to sequence multiple stage skills and decide when to advance between them, this one exists to wrap a single stage skill with process-level completion accounting an incident specifically needs — severity and blast radius, immediate mitigation, a demonstrated (not speculative) root cause, and a mandatory knowledge-closure record before the incident can be treated as closed.

A note on names: this skill (`incident-response`, the **process**) is not the same thing as `ai-orchestration:incident` (the **stage**) it dispatches. They are named differently specifically to avoid the collision — this plugin already has a stage skill at `skills/incident/`.

The exact entry point, completion criteria, and stop conditions are read live from `skills/incident-response/process.yaml` every time this skill runs. Follow the injected content exactly, not this framing paragraph.

## Process definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/incident-response/process.yaml"`

## What this orchestrator does not replace

`manifests/process.manifest.yaml` today maps a verb ("respond", "triage") plus a target type ("incident") to this process file. This skill does not consult that manifest at runtime — this skill's own `description` above is the routing mechanism.

## Resolving the target

Before dispatching anything: resolve exactly one observable symptom this incident is about (this process's own stop condition — *incident report does not resolve to an observable symptom* — is the incident-specific version of every other process's target-resolution stop condition, phrased around what an incident actually is: something observed, not something merely suspected). Load **`ai-orchestration:delivery-governance`** and read the target's current state; this process's own `entry` is stage `incident`, step `severity_classification`.

## Dispatch mechanics

This process has exactly one stage to dispatch, but it is not a single fire-and-forget call — an incident's own steps (severity classification, mitigation, root-cause analysis, knowledge closure, per `ai-orchestration:incident`'s own injected stage definition) are sequential within that one stage, and this process's own completion criteria check each of them independently rather than trusting one final self-report to cover all four.

1. **Compose the dispatch prompt** telling the subagent: (a) the resolved target and the observed symptom; (b) to use the `Skill` tool to invoke `ai-orchestration:incident` and follow its injected stage definition and playbook exactly — including its own hard sequencing rule that mitigation must not proceed without a recorded severity classification first (this process's own stop condition, not a suggestion); (c) that its own job is the full `incident` stage, since that is this process's only stage — unlike every other orchestrator in this plugin, there is no "next stage" to withhold context from; (d) to end its turn with exactly the Structured stage result block below.
2. **Dispatch via the `Agent` tool, synchronously**, `run_in_background: false`, `subagent_type: general-purpose`.
3. **Read the report skeptically, checking each of this process's four completion requirements independently** (Completion, below) rather than accepting a single `pass` as proof all four were genuinely satisfied — a report that says `pass` but only actually demonstrates mitigation, with severity classification asserted rather than recorded, does not clear this process's own bar.

## Structured stage result

    ## Stage Result: incident
    - Skill invoked: ai-orchestration:incident
    - Final step reached: <step id, e.g. knowledge_closure>
    - Result: pass | pass_with_risks | blocked | failure
    - Evidence: <bullet list covering, explicitly: severity/blast-radius record, mitigation evidence, demonstrated root cause, knowledge-closure.md path>
    - Blocking Questions: [] or ["...", ...]
    - Residual Risks: [] or ["...", ...]
    - Blind Re-Score: not-applicable | performed (role X scored Y, decision Z) | NOT performed
    - Notes: <short prose>

A missing or malformed report is treated as `failure`. A report whose Evidence does not separately cover all four items named above is treated as incomplete, not silently accepted as `pass`.

## Deciding whether to advance

There is no "next stage" to advance to in this process — `incident` is both the first and last stage. `pass` or `pass_with_risks` moves directly to Completion below, but only after the four-item evidence check above; `blocked` stops and surfaces the question verbatim, never answered on the requester's behalf; `failure` (including a missing/malformed or evidence-incomplete report) stops, retried once only after human confirmation.

**Blind Re-Score applies to this process's one stage the same as every other.** `skills/incident/stage.yaml` defines `gate_defaults: { minimum_score: 80, preferred_score: 90 }`. Check the `Blind Re-Score` field before accepting `pass`/`pass_with_risks`; if `NOT performed`, do not silently advance to Completion.

**Stop conditions, applied concretely:**

- *Incident report does not resolve to an observable symptom* — checked once, before the first dispatch; an incident that can't be pointed at something actually observed isn't ready to classify, let alone mitigate.
- *Mitigation is applied without a recorded severity classification* — this is checked inside the dispatched stage's own sequencing (severity before mitigation), but this orchestrator's own report review should independently confirm the order was respected, not just that both eventually happened.
- *Root cause is speculative, not demonstrated* — the same bar `ai-orchestration:fix-bug` applies to `debugging`, here applied to `incident`'s own root-cause step: an untested hypothesis is not a demonstrated cause even if the report calls it one.
- *The incident is closed (or a manual approval to close is requested) while knowledge_closure has not produced its required output* — do not treat this process as reaching Completion, and do not forward a close-approval request, until `knowledge-closure.md` genuinely exists and records either a real knowledge-artifact edit or an explicit no-change-needed justification.

## Completion

Do not report this run `completed` until this process's own `completion.requires` is satisfied, checked as four separate items, not inferred from one `pass`: severity level and blast radius recorded; immediate mitigation evidence recorded; demonstrated root cause recorded; `knowledge-closure.md` recording a real knowledge-artifact edit or an explicit no-change-needed justification. Produce a final summary naming each of these four explicitly, plus any residual risk still open and the explicit completion status.

## Meta-skill references

- **`ai-orchestration:reasoning`** — for judging whether a claimed root cause is genuinely demonstrated versus merely plausible, and the self-critique pass before declaring the incident closed.
- **`ai-orchestration:delivery-governance`** — for the state contract and the mandatory Blind Re-Score practice on this process's one stage.

## Instructions

1. Resolve the target's observable symptom before dispatching anything.
2. Dispatch the `incident` stage as one synchronous `Agent`-tool call, requiring the Structured stage result block back.
3. Check the report against all four completion items independently, plus the Blind Re-Score field, before treating the run as done.
4. Stop immediately on `blocked` or `failure`, including an evidence-incomplete report.
5. Do not report the run `completed`, and do not forward any close-approval request, until `knowledge-closure.md` genuinely exists per the stop condition above.
6. If you are re-reading this skill after `skills/incident-response/process.yaml` changed, trust what you just read above over memory of a previous run.
