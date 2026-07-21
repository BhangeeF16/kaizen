---
name: implementation
description: "Use when executing an approved implementation slice: writing or changing backend code (.NET Minimal API modules, CQRS/MediatR handlers, persistence, audit/outbox, Kafka/RabbitMQ adapters) within an accepted design and implementation-plan.md, doing approved frontend work, running the changed-surface security review, validating Docker Compose/runtime behavior for the change, or updating canonical docs and manifests for changed behavior. This is the Implementation stage — it does not gather requirements (Planning's job, before this stage) or produce the technical design (Design's job, before this stage), and it does not review the resulting diff for correctness/simplification (Code Review's job, immediately after) or prove acceptance evidence (Verification's job, after code review) — it turns an already-approved design and plan into working code plus each step's own required evidence, without expanding scope."
---

# Implementation

Implementation executes an approved design and implementation plan without expanding product scope. Work happens in source code, feature documents, tests, and implementation-evidence sections — not in requirements or technical design, both of which must already be accepted before this stage starts. Do not start adjacent features. Do not skip verification because the build passes. Do not move to the next step while material questions are unanswered. Do not overwrite user changes.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the domain competencies it draws on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could, matching the same anti-drift guarantee already proven for `/plan` and `/design`. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/implementation/stage.yaml"`

## Playbook (live)

The following also governs this stage, including the Inputs/Outputs/Not-Todo-List that scope what "done" means here. It is read live from `skills/implementation/playbook.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/implementation/playbook.md"`

## Bundled competency references

This stage draws on three domain competencies, matching `skills/implementation/playbook.md`'s own Related Documents list and confirmed against each step's `role`/`supporting_roles` field in `manifests/execution-role.manifest.yaml` (not assumed from the stage names alone):

- **Backend competency** (`backend.md`) governs `backend_implementation` directly (`backend_developer` role, with `db_administrator` as a supporting role for persistence/migration/index concerns) and materially informs the Backend-Developer evidence side of `implementation_review`.
- **Frontend competency** (`frontend.md`) governs `frontend_implementation` directly (`frontend_developer` role). Read its own "When To Load" section carefully before treating this step as routine: as of this competency file's own current text, it says to load itself "only for UI discovery, frontend architecture planning, frontend documentation, or review of future UI documents" and explicitly "Do not start frontend implementation without an approved Milestone 10 execution plan" — its own "Related Stages" list names `planning_design`, `documentation`, and `review`, and does not name `implementation` at all. This is a real, currently-live discrepancy between this stage's own step list (which does define a `frontend_implementation` step) and the bundled competency's own stated scope — not a mistake this skill resolves by picking a side, since neither file is this skill's own content to edit. Before executing `frontend_implementation` as routine work, confirm a Milestone 10 execution plan is actually approved; if none exists, treat the absence itself as exactly the kind of missing precondition `kickoff_readiness`'s own stop conditions exist to catch, and ask rather than proceeding.
- **Testing competency** (`testing.md`) is not tied to one single step in this stage's own sequence — it is the validation baseline for both `backend_implementation` and `frontend_implementation` (via `backend_developer`'s and `frontend_developer`'s own `testing` competency membership in the execution-role manifest) and the direct evidence base `implementation_review` (`team_lead`) checks before deciding whether to advance.

Not bundled here: `security.md` (`security_review`'s own `security_reviewer` role competency — load `skills/_shared/competencies/security.md` directly for that step, or defer to the `code-review`/`verification` stage skills, both of which bundle it); `operations.md`/`performance.md` (`runtime_validation`'s own `devops_ops` role competency, plus `db_administrator`'s supporting-role competencies on `backend_implementation`); `documentation.md` (`documentation_update`'s own `documentation_steward` role competency — see the Documentation standards cross-reference below instead); and `architecture.md` (part of `team_lead`'s own competency list for `kickoff_readiness`/`implementation_review`, but `team_lead`'s actual job on both of those steps is sequencing/scoring/evidence review, which the `delivery-governance` and `reasoning` meta-skills below cover more directly than restating `architecture.md` here would).

### Backend competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/backend.md"`

### Frontend competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/frontend.md"`

### Testing competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/testing.md"`

## Documentation standards (cross-reference)

`documentation_update` (`documentation_steward`) updates canonical docs and manifests for changed behavior — that step's own metadata, lifecycle-status, link, and table rules belong to the `documentation-standards` meta-skill (`skills/documentation-standards/SKILL.md`, live-injecting `skills/documentation-standards/documentation-standard.md`), not restated here; load it whenever this step runs. Every `Write`/`Edit` this step performs against a Markdown Knowledge Object in this repository is also mechanically checked by the already-merged `bin/check-doc-quality-gates.py` hook (front matter present, `type`/`status` on the approved lists, no dangling relative links) — a denial from that hook is not a false positive to work around, it is the same rule this meta-skill states, enforced instead of merely suggested. If the work this stage is executing is itself tracked via a `.agent/exec-plans/*.md` ExecPlan, load the `exec-plans-standard` meta-skill instead for that specific file's own formatting and living-document rules — it is a deliberately different envelope than an ordinary Markdown Knowledge Object, and `documentation-standards` does not govern it.

## Meta-skill references

- **`reasoning`** (`skills/reasoning/SKILL.md`) — load alongside every step: decomposing an ambiguous implementation request into fact/inference/recommendation/open question, deciding whether an unclear input is genuinely material enough to stop and ask rather than guess, attaching confidence labels to non-trivial claims in implementation evidence, and running the self-critique pass before handing evidence to Code Review.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) — load for `kickoff_readiness` (reading the target's current stage/step/role/result before starting) and for `implementation_review` (recording the result and deciding where it routes next). This stage's own `gate_defaults` define `minimum_score: 80`/`preferred_score: 90` — exactly the shape `delivery-governance.md`'s own Blind Re-Score section requires an independent, role-split re-score for before a passing-shaped transition is treated as final. `bin/gate-orchestrate-transition.py`'s own Milestone 3 check applies this unconditionally to every stage's gate (its own source comment: "every step's gate in this rulebook routes on a numeric score... this applies unconditionally here, not only to code_review/verification"), so `implementation_review` is genuinely subject to it too, not only the two stages most commonly associated with scored gates. Do not report `implementation_review`'s result as final without an on-disk blind-re-score record (`bin/record-blind-rescore.py`) — the hook denies the transition otherwise.
- **`governance`** (`skills/governance/SKILL.md`) — load for the Stage State Gates this stage's own transitions are independently re-checked against (current/next step exists, role exists, required evidence present, blocking questions answered, security evidence present) and for the documentation-acceptance rules `documentation_update` must satisfy.
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — load for how to execute this stage's own steps: script-first preference for repetitive validation, lazy/ranged file reads over backend/frontend source trees, precision edits instead of full-file rewrites, and instantiating a fresh sub-agent per execution role rather than continuing one context across `backend_developer`/`frontend_developer`/`security_reviewer`/`devops_ops`/`documentation_steward`/`team_lead`.
- **`exec-plans-standard`** (`skills/exec-plans-standard/SKILL.md`) — load when the slice being implemented is itself tracked by an ExecPlan's own Concrete Steps and living-document sections, rather than (or in addition to) a standalone `implementation-plan.md`.

## Instructions

1. Identify which step of the sequence above applies to the current request. Do not skip `kickoff_readiness` — it confirms prerequisites, the validation gate, and stop conditions before any implementation work starts.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — do not skip an output because it seems redundant or the answer seems obvious.
3. Before executing `frontend_implementation`, apply the Frontend competency caution above: confirm an approved Milestone 10 execution plan actually exists rather than assuming this step is routine just because the stage definition lists it.
4. Do not report `security_review`, `runtime_validation`, or `documentation_update` as complete without their own `required_outputs` actually produced — a passing `backend_implementation`/`frontend_implementation` does not substitute for the security, runtime, or documentation evidence those later steps own.
5. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
6. Do not advance to Code Review while `implementation_review`'s own required outputs (go-to-verification decision, residual risks) are missing, and do not treat that decision as final until the blind-re-score requirement in the Meta-skill references section above is satisfied.
7. If you are re-reading this skill after `skills/implementation/stage.yaml`, `skills/implementation/playbook.md`, or any bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
