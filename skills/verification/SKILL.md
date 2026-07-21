---
name: verification
description: "Use when implementation and code review are done and behavior needs to be proven before acceptance: reviewing test results, edge cases, and failure-path evidence; reviewing security evidence (authorization/tenant-isolation validation, residual security risks); reviewing runtime/Docker-Compose evidence; validating documentation metadata, links, and vector-refresh evidence; or deciding verification readiness (score, transition decision). This is the Verification stage — it runs after Code Review and before Acceptance; it does not implement code, does not perform the diff-level correctness/simplification review itself (Code Review's job, before this stage), and does not make the final accept/reject/ship call on the feature as a whole (Acceptance's job, after this stage) — it proves the evidence Acceptance will judge."
---

# Verification

Verification proves behavior, failure paths, documentation validity, security checks, and acceptance-criteria coverage. Run the narrowest meaningful tests first, then broader regression checks. Treat failed evidence as a blocker, not as a note to ignore. Do not accept work based only on compilation. Do not skip negative or failure-path cases. Do not claim docs are valid without link and metadata checks. Do not advance if validation evidence is missing.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the domain competencies it draws on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could, matching the same anti-drift guarantee already proven for `/plan` and `/design`. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/verification/stage.yaml"`

## Playbook (live)

The following also governs this stage, including the Inputs/Outputs/Not-Todo-List that scope what "done" means here. It is read live from `skills/verification/playbook.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/verification/playbook.md"`

## Bundled competency references

This stage draws on two domain competencies, matching `skills/verification/playbook.md`'s own Related Documents list — confirmed directly against `manifests/execution-role.manifest.yaml` rather than assumed, since `qa_engineer`'s own full competency list (`testing`, `business_analysis`, `operations`, `security`) is broader than just these two:

- **Testing competency** (`testing.md`) governs `test_evidence_review` directly (`qa_engineer` role, with `db_administrator` as a supporting role for data-integrity and query-plan evidence) and is the baseline `verification_review` (`team_lead`) checks results against.
- **Security competency** (`security.md`) governs `security_evidence_review` directly (`security_reviewer` role) and is also part of `qa_engineer`'s own competency list for `test_evidence_review` — negative/authorization/cross-tenant test coverage is exactly where the two overlap.

Not bundled here: `business_analysis.md` (part of `qa_engineer`'s competency list — its use in `test_evidence_review` is confirming test coverage actually maps to accepted acceptance criteria, which is closer to a reasoning/evidence-completeness judgment than to `business-analysis.md`'s own primary subject of requirement-gathering, so the `reasoning` meta-skill below covers this more directly); `operations.md` (`runtime_evidence_review`'s own `devops_ops` role competency — this step reviews evidence `implementation.stage.yaml`'s own `runtime_validation` step already produced, it does not re-run runtime validation from scratch, so the operations competency's primary home is the Implementation stage skill, not here); `documentation.md` (`documentation_evidence_review`'s own `documentation_steward` role competency — see the Documentation standards cross-reference below instead); and `architecture.md` (part of `team_lead`'s own competency list for `verification_review`, same treatment as every other team_lead disposition step in this migration's stage skills — covered by `delivery-governance` and `reasoning` below rather than restated here).

### Testing competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/testing.md"`

### Security competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/security.md"`

## Documentation standards (cross-reference)

`documentation_evidence_review`'s own `required_outputs` — metadata validation, link validation, vector evidence — are exactly what the `documentation-standards` meta-skill (`skills/documentation-standards/SKILL.md`) and the `governance` meta-skill's injected `quality-gates.md` content (the structure/metadata/active-old-path/manifest/vector audits) already define; load both explicitly for this step rather than reinventing what "valid" means here. `bin/check-doc-quality-gates.py` mechanically re-checks the metadata and dangling-link subset of this on every `Write`/`Edit` to a Markdown Knowledge Object — a clean run of that hook during Implementation and Code Review is evidence toward this step, not a substitute for actually reviewing it here.

## Meta-skill references

- **`reasoning`** (`skills/reasoning/SKILL.md`) — load alongside every step: distinguishing "the test asserts the right thing" (fact, once actually run) from "this probably covers the edge case" (inference) from "consider adding a negative test for X" (recommendation), deciding whether a gap in coverage is genuinely material enough to block, attaching confidence labels to evidence you did not personally re-run, and running the self-critique pass before handing verification evidence to Acceptance.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) — load for `verification_review`, and treat its Blind Re-Score requirement as mandatory for this stage, exactly as for Code Review. `verification.stage.yaml`'s own `gate_defaults` define `minimum_score: 80`/`preferred_score: 90`, and `verification_review`'s own `required_outputs` are literally "verification score" and "transition decision" — the same shape `delivery-governance.md`'s own Blind Re-Score section requires an independently dispatched `team_lead`-role agent to produce, given only the findings from the role that owns them (here, `qa_engineer`'s test-evidence findings and `security_reviewer`'s security-evidence findings), never the original self-report. `bin/gate-orchestrate-transition.py`'s own Milestone 3 check denies `verification_review`'s transition without a matching on-disk blind-re-score record (`bin/record-blind-rescore.py`), or if a recorded blind re-score's transition decision disagrees with what is being requested — this is real, already-merged, already-enforced behavior on this exact stage's exact gate. If the blind re-score's decision genuinely differs from the original self-report, do not silently keep the more favorable one — check `verification.stage.yaml`'s own real `transition_defaults` before assuming the destination changed (a differing score does not always mean a different destination), and route to `on_material_unknown` or hold for manual review if it does.
- **`governance`** (`skills/governance/SKILL.md`) — load for the Stage State Gates this stage's own transitions are independently re-checked against, and for `documentation_evidence_review`'s own audits (see the Documentation standards cross-reference above).
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — load for how to execute this stage's own steps: preferring a reusable script over manual re-verification for deterministic checks (link validation, test re-runs, metadata audits), narrow/targeted evidence review rather than a full-repository sweep, and instantiating a fresh sub-agent per execution role (`qa_engineer`, `security_reviewer`, `devops_ops`, `documentation_steward`, `team_lead`) rather than continuing one context across all five — this is also the exact mechanism the Blind Re-Score practice above depends on.
- **`exec-plans-standard`** (`skills/exec-plans-standard/SKILL.md`) — load when the work under verification is itself tracked by an ExecPlan's own Concrete Steps, Validation and Acceptance section, and living-document sections.

## Instructions

1. Identify which step of the sequence above applies to the current request. `test_evidence_review` runs first; do not skip straight to `verification_review` without the evidence steps that precede it.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — a claim of "it passed" without the actual command output, test name, or artifact it came from is not evidence.
3. Cover negative and failure-path cases explicitly for `test_evidence_review` (forbidden access, poison work, duplicate messages, invalid payloads, as applicable) — a happy-path-only pass is not a complete review.
4. Do not report `documentation_evidence_review` complete without actually running the metadata, link, and vector checks named in the Documentation standards cross-reference above — a document that merely looks right is not the same as one that was checked.
5. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
6. Do not finalize `verification_review`'s score and transition decision without the mandatory blind-re-score record described in the Meta-skill references section above — `bin/gate-orchestrate-transition.py` will deny the transition without one.
7. Do not advance to Acceptance while any of `test_evidence_review`, `security_evidence_review`, `runtime_evidence_review`, or `documentation_evidence_review`'s own required outputs are missing — a strong result on one does not substitute for evidence on another.
8. If you are re-reading this skill after `skills/verification/stage.yaml`, `skills/verification/playbook.md`, or any bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
