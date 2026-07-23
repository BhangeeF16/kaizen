---
id: GUIDE-PLAYBOOK-INCIDENT
title: "[GUIDE] Incident Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - incident
  - operations
depends_on:
  - $root/skills/incident/stage.yaml
related:
  - $root/manifests/process.manifest.yaml
  - $root/skills/debugging/playbook.md
  - $root/skills/reasoning/reasoning.md
last_updated: 2026-07-19
---

# Incident Playbook

## Purpose

Use this playbook when the current stage is `incident`. An incident is something observably wrong in a running system that needs an immediate response distinct from an ordinary bug fix — the bug-fix flow has no concept of production impact, urgency, or a rollback-first response distinct from a root-cause-first one. Since the 2026-07-23 command-surface reduction, no command dispatches this stage; it is preserved for when a real production deployment (and a sensing mechanism that can report incidents) exists. This playbook exists to receive that kind of signal, whether it comes from a real running system (once one exists) or, until then, from a clearly-labeled synthetic exercise.

## The What

Four steps, always in this order: `severity_classification` (how bad, how urgent), `immediate_mitigation` (stop the bleeding — explicitly allowed to be temporary or imperfect), `root_cause_analysis` (find the demonstrated cause, not a guess), and `knowledge_closure` (the terminal step — the incident does not close without either a real edit to a business rule, an ADR, a competency file, or a playbook, or an explicit, recorded "no knowledge change needed, here is why").

## The Where

Every artifact this process produces — severity classification, mitigation notes, root-cause findings, and `knowledge-closure.md` — lives under `.agent/incidents/<incident-YYYY-MM-DD-slug>/`, a dated record sibling to the existing `.agent/milestones/` and `.agent/runs/` convention, outside this repository's own `$root` (untracked, machine-local; see `process.manifest.yaml`'s `incident` target type). A real knowledge change made *because of* the incident — a business rule, ADR, competency, or playbook edit — is filed in its own real canonical owner, same as any other knowledge change; only the incident's own record of what happened and why lives under `.agent/incidents/`.

## The How

Load `incident.stage.yaml`. Run `severity_classification` first: state how bad this is and how far it reaches (blast radius — one tenant, one capability, every capability), and whether mitigation is urgent enough to start before root cause is understood. This decides how the next two steps are paced, not whether they run — every incident runs all four steps.

Run `immediate_mitigation` next, owned by whichever role fits the affected surface (`devops_ops` for a runtime/infrastructure symptom, `backend_developer` for an application-level one — the stage names `devops_ops` as the default role with `backend_developer` as a supporting role; pick whichever actually owns the affected surface). The output here is explicitly allowed to be temporary or imperfect — a feature flag flipped off, a bad message parked in a dead-letter queue, a rollback of the last deploy. Do not wait for a full root-cause understanding before applying a mitigation that is already known to be safe.

Run `root_cause_analysis` next, again owned by whichever role fits the affected surface. Reuse [Debugging Playbook](../debugging/playbook.md)'s single-hypothesis discipline exactly — a demonstrated root cause, confirmed by reading the actual code, logs, or data involved, not a plausible-sounding guess. Do not proceed to `knowledge_closure` on a speculative cause.

Run `knowledge_closure` last. This is the mandatory step the whole process exists to enforce, mirroring the same discipline `skills/governance/documentation-governance.md` already applies to retiring a stale document: nothing closes silently. Apply [Reasoning Competency](../reasoning/reasoning.md)'s "Capturing a Lesson" pattern directly — name the specific guidance that would have prevented this incident, decide which document type it belongs in (business rule, ADR, competency, or playbook), make the edit or record why none is needed, and confirm the edit actually closes the gap. Record the outcome in `knowledge-closure.md`: either a real link to the edit made, or an explicit, substantive justification for why no knowledge change was warranted — never a placeholder, and never silence. `knowledge_closure`'s gate refuses (`on_missing_evidence`, looping back to `knowledge_closure` itself) until `knowledge-closure.md` exists and says something real.

## Inputs

- The incident report or observed symptom (for a synthetic exercise: a clearly-labeled, invented, in-domain scenario, explicitly not a real production event).
- Whatever runtime evidence exists (once Milestone 5's structured logging exists in production, this includes real log output; until then, whatever was actually observed).
- [Debugging Playbook](../debugging/playbook.md) for the root-cause discipline.
- [Reasoning Competency](../reasoning/reasoning.md) for the knowledge-capture discipline.

## Outputs

- Severity level and blast radius.
- Mitigation evidence, explicitly allowed to be temporary.
- A demonstrated (not speculative) root cause.
- `knowledge-closure.md` — a real knowledge-artifact edit or an explicit no-change-needed justification.

## Not Todo List

- Do not skip `immediate_mitigation` because root cause is not yet known — the two are deliberately separable.
- Do not accept a speculative root cause; reuse the debugging playbook's single-hypothesis discipline.
- Do not close an incident, or request manual approval to close it, without `knowledge-closure.md` recording a real edit or a real, substantive "no change needed" justification.
- Do not label a synthetic/test incident ambiguously — every artifact it produces must read as clearly fictional, never mistakable for a real incident record.
- Do not restate a business rule, ADR, competency, or playbook's content inside `knowledge-closure.md` — link to the real canonical edit instead.

## Related Stage

- [Incident Stage](../incident/stage.yaml)

## Related Documents

- [Debugging Playbook](../debugging/playbook.md)
- [Reasoning Competency](../reasoning/reasoning.md)
- [Documentation Governance](../governance/documentation-governance.md)
