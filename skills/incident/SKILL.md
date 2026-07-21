---
name: incident
description: "Use when something is observably wrong in a running production system and needs an immediate, urgency-aware response distinct from an ordinary bug fix — classifying severity and blast radius, applying a fastest-safe mitigation that is explicitly allowed to be temporary or imperfect before root cause is understood, then finding the demonstrated root cause, then closing the loop with a mandatory knowledge update. Also use for a clearly-labeled synthetic/exercise incident run before a real production system exists. This is the Incident stage — distinct from Debugging (`debugging`, which has no concept of production impact, urgency, or a rollback-first response) because an incident starts with severity/urgency triage and explicitly separates \"stop the bleeding\" from \"find the real cause,\" and its terminal step never closes without a real knowledge-base edit or an explicit, substantive justification for why none was needed."
---

# Incident

An incident is something observably wrong in a running system that needs an immediate response distinct from an ordinary bug fix. Four steps, always in this order: classify severity and urgency, apply a mitigation that is explicitly allowed to be temporary or imperfect, find the demonstrated (not speculative) root cause, then close the loop with a mandatory knowledge update — the incident does not close silently.

Incident artifacts — severity classification, mitigation notes, root-cause findings, and `knowledge-closure.md` — live under `.agent/incidents/<incident-YYYY-MM-DD-slug>/`, outside this plugin, a dated record sibling to the existing `.agent/milestones/` and `.agent/runs/` convention. A real knowledge change made *because of* the incident — a business rule, ADR, competency, or playbook edit — is filed in its own real canonical owner, the same as any other knowledge change; only the incident's own record of what happened and why lives under `.agent/incidents/`.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the two domain competencies its mitigation/root-cause steps draw on, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/incident/stage.yaml"`

## Playbook (live)

The following also governs this stage, including the mandatory "nothing closes silently" discipline on `knowledge_closure`, where incident artifacts live, and the Inputs/Outputs/Not-Todo-List that scope what "done" means for `incident`. It is read live from `skills/incident/playbook.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/incident/playbook.md"`

## Bundled competency references

`severity_classification` (`team_lead`) and `knowledge_closure` (`documentation_steward`, supporting `team_lead`) do not draw on a single fixed domain competency the way a technical-design step does — their job is severity/urgency judgment and knowledge-capture discipline, covered by the `delivery-governance` and `reasoning` meta-skills referenced below, not a domain competency bundled here.

`immediate_mitigation` and `root_cause_analysis`, by contrast, are explicitly situational per this stage's own playbook: "`devops_ops` for a runtime/infrastructure symptom, `backend_developer` for an application-level one... pick whichever actually owns the affected surface." Both competencies below are bundled for exactly that reason — which one is primary depends on the affected surface, not on the stage itself:

- **Operations competency** (`operations.md`) governs `immediate_mitigation`'s default role (`devops_ops`: `operations, security, performance`) directly, and is also one of `root_cause_analysis`'s supporting-role competencies (`devops_ops` and `db_administrator` both list `operations`).
- **Backend competency** (`backend.md`) governs `root_cause_analysis`'s default role (`backend_developer`: `backend, testing, security`) directly, and is a supporting-role competency for `immediate_mitigation` (`backend_developer` listed as `immediate_mitigation`'s own `supporting_roles`) and for `root_cause_analysis` (`db_administrator` also lists `backend`).

Not bundled: `architecture.md` (on `team_lead`'s own competency list for `severity_classification`, but severity/blast-radius judgment is a delivery-governance question here, not a technical-design one — deferred to `skills/design/SKILL.md` for actual design work); `security.md` and `performance.md` (on `devops_ops`'s and `backend_developer`'s competency lists, but this stage has no dedicated `security_reviewer` or performance-review step of its own — a security gap escalates via `on_security_gap` to `verification`'s `security_evidence_review`, the same pattern as `debugging`); `documentation.md` (on `documentation_steward`'s list for `knowledge_closure`, but the formatting rules that step's canonical-edit output needs belong to the `documentation-standards` meta-skill, not a bundled competency file here).

### Operations competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/operations.md"`

### Backend competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/backend.md"`

## Cross-stage and meta-skill references

- **`debugging`** (`skills/debugging/SKILL.md`) — `root_cause_analysis` explicitly reuses that stage's single-hypothesis discipline: form one root-cause hypothesis at a time, confirm it against real code, logs, or data, and do not proceed to `knowledge_closure` on a speculative cause. Load the `debugging` skill for that discipline directly rather than re-deriving it here — do not accept a plausible-sounding guess as "demonstrated."
- **`reasoning`** (`skills/reasoning/SKILL.md`) — mandatory, and the one competency this stage's own playbook names by path: `knowledge_closure` applies `reasoning.md`'s "Capturing a Lesson" pattern directly — name the specific guidance that would have prevented the incident, decide which document type it belongs in (business rule, ADR, competency, or playbook), make the edit or record why none is needed, and confirm the edit actually closes the gap. Also load it for `severity_classification`'s own materiality judgment (is this genuinely severe enough to warrant `ask_user_required_question` before mitigating) and for the self-critique pass before reporting root cause as demonstrated.
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — this stage has the sharpest time-pressure dynamics of any of the eleven stages, which makes conduct discipline matter more, not less. "Sub-agents Instance Per Role" applies directly: `severity_classification` (team_lead), `immediate_mitigation` (devops_ops or backend_developer), `root_cause_analysis` (backend_developer or devops_ops/db_administrator), and `knowledge_closure` (documentation_steward) are four different execution roles in strict sequence — instantiate a fresh, isolated sub-agent per role rather than continuing in one context, exactly the isolation rule this meta-skill describes as a mechanical fact when the conductor runs a step, and a discipline to apply by hand otherwise. "Durable State Pointers" also applies directly: incident evidence lives under `.agent/incidents/<incident-YYYY-MM-DD-slug>/` — point to that path rather than re-pasting severity findings, mitigation notes, or root-cause evidence into conversational output, especially under the time pressure this stage assumes.
- **`governance`** (`skills/governance/SKILL.md`) — `knowledge_closure`'s "nothing closes silently" rule mirrors `skills/governance/documentation-governance.md`'s own document-lifecycle discipline directly (this stage's playbook says so explicitly); load this skill when judging whether a "no knowledge change needed" justification is actually substantive or just a placeholder.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) — this stage's state (current step, role, result, blocking questions) is read at entry and written at every transition, the same as every other stage; `severity_classification` and `knowledge_closure` both carry `team_lead` as owner or supporting role, so load this skill for the state-contract mechanics behind the severity/gate decisions those two steps make.
- **`documentation-standards`** (`skills/documentation-standards/SKILL.md`) — load it for the real canonical edit `knowledge_closure` produces (a business rule, ADR, competency, or playbook change) — that edit follows this knowledge base's ordinary Markdown/front-matter/lifecycle rules even though `knowledge-closure.md` itself, living under untracked `.agent/incidents/`, does not.

## Instructions

1. Run `severity_classification` first, always. State how bad this is and how far it reaches (blast radius — one tenant, one capability, every capability) and whether mitigation is urgent enough to start before root cause is understood. This decides how the next two steps are paced, not whether they run — every incident runs all four steps.
2. Run `immediate_mitigation` next, owned by whichever role actually fits the affected surface (default `devops_ops`, `backend_developer` as the named supporting role — pick based on the real surface, not a fixed assignment). The output here is explicitly allowed to be temporary or imperfect. Do not wait for a full root-cause understanding before applying a mitigation already known to be safe.
3. Run `root_cause_analysis` next, again owned by whichever role fits the affected surface. Reuse the `debugging` skill's single-hypothesis discipline exactly. Do not proceed to `knowledge_closure` on a speculative cause.
4. Run `knowledge_closure` last. Apply the `reasoning` skill's "Capturing a Lesson" pattern directly. Record the outcome in `knowledge-closure.md`: either a real link to the edit made, or an explicit, substantive justification for why no knowledge change was warranted — never a placeholder, never silence. `knowledge_closure`'s own gate (`on_missing_evidence`, looping back to itself) refuses to pass until `knowledge-closure.md` exists and says something real.
5. Label any synthetic/test incident unambiguously in every artifact it produces — never mistakable for a real incident record.
6. Do not restate a business rule, ADR, competency, or playbook's content inside `knowledge-closure.md` — link to the real canonical edit instead.
7. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
8. If you are re-reading this skill after `skills/incident/stage.yaml`, `skills/incident/playbook.md`, or either bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
