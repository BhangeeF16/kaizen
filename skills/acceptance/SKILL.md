---
name: acceptance
description: "Use once verification evidence already exists for a slice and the work needs a final accepted/blocked/returned decision — auditing validation evidence for assumptions, edge cases, and residual risks; issuing an accepted, blocked, or returned decision on a completed slice; or recording the acceptance outcome (updated feature status, evidence links) once that decision is made. This is the Acceptance stage — it does not itself produce verification, test, or security evidence (Verification's job, before this stage starts) and it does not draft or review the implementation diff (Implementation/Code Review's job); it is the final judgment call on already-produced evidence, plus the durable record of that judgment."
---

# Acceptance

Acceptance decides whether the work in front of it is complete, blocked, or needs to return to an earlier stage step — never a rubber stamp. Load the stage definition, review the verification evidence already produced, separate confirmed facts from assumptions, and state residual risks and edge cases explicitly before calling anything complete. Do not mark work complete while required user input is still missing, and do not advance on a score below the stage minimum.

Acceptance outputs — the acceptance result, assumptions, edge cases, residual risks, and the updated feature status — live with the feature being accepted, not in this plugin.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the domain competencies its steps draw on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/stages/acceptance.stage.yaml"`

## Playbook (live)

The following also governs this stage, including the Inputs/Outputs/Not-Todo-List that scope what "done" means for acceptance. It is read live from `playbooks/acceptance.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/playbooks/acceptance.md"`

## Bundled competency references

This stage's first and central step, `acceptance_audit`, runs under the `qa_engineer` role. Per `manifests/execution-role.manifest.yaml`, `qa_engineer`'s competencies are `testing`, `business_analysis`, `operations`, and `security`. Of those four, two are the primary, always-relevant competencies for this step and are bundled below as real reference files inside this skill's own folder (`references/testing-competency.md`, `references/business-analysis-competency.md`), matching `/design`'s and `init-workspace`'s precedent — each bundled file is itself a one-line live-injection wrapper of its source competency for anyone who opens it directly from a shell; this `SKILL.md` does not depend on that indirection and injects both competencies' real content directly below instead (Claude Code's dynamic-content substitution is single-pass, not recursive — see `/design`'s own `SKILL.md` for the empirical finding that decided this).

- **Testing competency** (`testing.md`) is the primary competency for `acceptance_audit`: it is the only domain competency whose own "Related Stages" section names `acceptance_audit` directly alongside a two-way cross-reference back to this stage's own playbook (`testing.md`'s "Required Context" links `playbooks/acceptance.md`), and its "Validation Evidence" section maps directly onto this step's `required_outputs` (`validation checklist`, `residual risks`).
- **Business Analysis competency** (`business-analysis.md`) is the secondary competency for `acceptance_audit`: its own "When To Load" list names "Acceptance criteria and readiness review" explicitly, and its "Validation Evidence" section ("Acceptance criteria name the actor, capability, data change, and failure path") is what the audit checks requirements-readiness against when producing `assumptions` and `edge cases`.
- **Operations competency** (`operations.md`) and **Security competency** (`security.md`) are also on `qa_engineer`'s competency list and both self-declare `acceptance_audit` as a related stage, but neither is universal to every acceptance audit the way the two above are — `operations.md` matters only when the accepted change touches runtime, Docker Compose, or broker behavior, and `security.md` only when it touches auth, tenant isolation, secrets, or another security-sensitive surface (`acceptance.stage.yaml`'s own `acceptance_audit` step, unlike `design.stage.yaml`'s `technical_design`, does not carry a `security_checks` list, so security evidence review here is conditional on the change, not mandatory every time). They are not bundled in full here to keep this skill focused on what's actually primary; when the change under review is runtime- or security-sensitive, read `competencies/operations.md` or `competencies/security.md` directly, the same way `/design` deferred bundling those same two files for its own conditional steps.
- **Documentation competency** (`documentation.md`) is `documentation_steward`'s sole competency and is the one this stage's `record_outcome` step draws on — it is bundled in full in the sibling `documentation` stage skill (`skills/documentation/SKILL.md`), not duplicated here. For `record_outcome` specifically, the evidence-recording and lifecycle-status conventions it must follow are governed more directly by the `documentation-standards` and `governance` meta-skills below than by that competency's own broader knowledge-base-restructuring content.

### Testing competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/testing.md"`

### Business Analysis competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/business-analysis.md"`

## Cross-cutting meta-skill references

This stage depends on more than one cross-cutting meta-skill, not just one — load each explicitly rather than paraphrasing its rules from memory:

- **`reasoning`** underlies every step here, not just one: sorting `acceptance_audit`'s findings into fact/inference/recommendation/open-question, deciding whether an unknown is genuinely material enough to trigger `on_material_unknown`, and running the self-critique pass before `final_decision` is issued all come from the `reasoning` meta-skill (`skills/reasoning/SKILL.md`), never restated here.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) governs `final_decision` directly: this stage's own `gate_defaults` set `minimum_score: 80` and `preferred_score: 90`, which makes `final_decision` exactly the kind of scored gate the Blind Re-Score practice applies to — a `team_lead`-role agent must independently produce the accepted/blocked/returned decision from `acceptance_audit`'s findings alone, never from the original self-report or the diff directly. It also governs reading and writing the target's `## Status` block (or `process-state.yaml`, when the conductor is installed) that `final_decision`'s transition and `record_outcome`'s "updated feature status" output both depend on.
- **`governance`** (`skills/governance/SKILL.md`) governs `record_outcome`'s canonical-ownership and lifecycle-status questions — whether a document can be marked `Completed` (only once acceptance evidence genuinely exists, which is exactly what this stage produces) and the Stop Conditions this stage's own Not-Todo-List echoes ("do not rubber-stamp work," "do not hide incomplete validation").
- **`documentation-standards`** (`skills/documentation-standards/SKILL.md`) governs the metadata, front matter, and link conventions `record_outcome`'s "evidence links" output must follow.
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — named directly in this stage's own playbook Related Documents (`ai-contributor-guide.md`) — governs how the acting role should load context, when to ask a clarifying question instead of guessing on a blocked or unclear acceptance call, and how to hand off a required-question record rather than only raising it in conversation.

## Instructions

1. Identify which step of the sequence above applies. Do not run `final_decision` before `acceptance_audit` has actually produced its required outputs (`assumptions`, `edge cases`, `validation checklist`, `residual risks`) — a decision issued without them is exactly the rubber-stamping this stage's own Not-Todo-List forbids.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — do not skip an output because it seems redundant or the answer seems obvious.
3. Apply the `delivery-governance` meta-skill's Blind Re-Score practice to `final_decision` before treating it as final — this stage's gate is scored (`minimum_score: 80`, `preferred_score: 90`), so a `team_lead`-role agent must independently reach the accepted/blocked/returned decision from `acceptance_audit`'s findings, not from `acceptance_audit`'s own self-report.
4. When `blocking_unknown_action` or `on_material_unknown` calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue. Use the `reasoning` meta-skill's materiality check before deciding an unknown is (or is not) genuinely blocking.
5. Do not report `record_outcome` as complete without both an updated feature status and evidence links actually recorded — a decision that exists only in conversation is not yet a durable record.
6. Route on the transitions above exactly as stated: `on_score_below_minimum` returns to `verification.verification_review`, `on_failure` routes to `debugging.reproduce_failure`, `on_docs_drift` routes to `documentation.canonicalize_documents`, and `on_pass`/`on_pass_with_risks` both advance to `knowledge_maintenance.detect_drift` — do not invent a different destination because it seems more convenient.
7. If you are re-reading this skill after `stages/acceptance.stage.yaml`, `playbooks/acceptance.md`, or either bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
