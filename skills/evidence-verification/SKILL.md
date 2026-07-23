---
name: evidence-verification
description: "Use at every workflow checkpoint of a flattened delivery run, in-session by the orchestrating delivery-lead — never as an Agent-tool dispatch: mechanically confirming a stretch's required outputs exist, factually reading whether that evidence satisfies the accepted acceptance criteria or user story, and routing the run per the real transition table. This replaces the retired Blind Re-Score practice for flattened commands: the orchestrator directed the work, so a blind re-score makes no sense — independence comes from the distinct reviewer roles already in the flow, and this check verifies evidence instead. Trigger at the eight checkpoint positions of /develop (and the checkpoints of any other flattened command)."
---

# Evidence Verification

The delivery-lead's in-session gate check, run at each checkpoint position with no subagent dispatch. It has exactly two parts, in order:

1. **Mechanical check** — do the stretch's required outputs exist as real files/content, per each action's own reported locations? This part is scriptable and involves no judgment: an output is present or it is not. A missing output ends the check — route on missing evidence; do not proceed to part 2 to argue the gap away.
2. **Factual read** — does that evidence, read plainly, actually satisfy the accepted acceptance criteria or user story? This is a judgment call, but a factual one: "criterion X asks for a denied-path test; the evidence contains one / does not." It is NOT a quality re-score — quality independence is already provided by the distinct reviewer roles in the flow (the code reviewer is not the implementer; the security reviewer implemented nothing; QA judges evidence it did not produce).

Two rules carried from the retired verification process apply to every checkpoint: a claim with no evidence entry behind it is not passing-shaped, regardless of the result field attached to it; and residual risks are recorded explicitly even when the list is empty.

## Escalation to the human

Ask the human only when part 2 is genuinely ambiguous after reading the artifacts — and ask a specific factual question ("can you confirm criterion X is met by Y", "does the recorded approval at Z cover this scope"), never a generic "confirm this score". Bounded by materiality: escalate when the call would materially change scope, ownership, a security boundary, or the acceptance outcome — not for every assumption.

## Gate defaults

Every stage in this rulebook gates at minimum score 80, preferred 90, with a blocking unknown always routed as a required question to the human (`continue_without_answer: false`). A result at or above minimum but below preferred advances as pass_with_risks with the risks named.

## The checkpoints, and what each produces

These were formerly dispatched team-lead steps; the delivery-lead now performs them in-session. `/develop` has eight (two productive); `/fix-bug` has five — `isolate_root_cause` (productive, below) plus `implementation_review`, `review_disposition`, `verification_review`, and `final_decision` reused from the shared table. Three are productive (they create artifacts, then verify); the rest are verifying only.

| Checkpoint (fix-bug only) | Inputs read | The delivery-lead produces |
| --- | --- | --- |
| isolate_root_cause (after reproduce_failure) — **productive** | failure evidence | root-cause hypothesis (one hypothesis at a time, tested against the evidence — a demonstrated cause, never a speculative one) and the minimal fix target |

| Checkpoint (position) | Inputs read | The delivery-lead produces |
| --- | --- | --- |
| planning_review (end of planning stretch) | planning.md, register with all rows promoted | readiness score, transition decision, residual risks |
| delivery_slice (in design stretch, after testability) — **productive** | planning.md, design.md | smallest useful implementation slice, stop conditions, readiness score |
| design_review (end of design stretch) | design.md, validation strategy | design readiness decision, residual risks, next implementation step |
| kickoff_readiness (start of implementation stretch) — **productive** | implementation-plan.md, design.md when applicable | prerequisites, validation gate, stop conditions, and the task distribution: which slices are backend-only, frontend-only, and genuinely independent (parallel-tracks independence test) versus interface-coupled (sequential) |
| implementation_review (end of implementation stretch) | implementation evidence | go-to-verification decision, residual risks |
| review_disposition (end of code-review stretch) | code review findings | code review score, transition decision, confirmation findings were addressed or explicitly deferred with an owner |
| verification_review (end of verification stretch) | verification evidence | verification score, transition decision |
| final_decision (after acceptance_audit) | acceptance audit | accepted/blocked/returned decision, outstanding questions |

## Routing table (transcribed live from each stage.yaml's transition_defaults — re-verify against those files if they have changed)

A destination naming a worker action means re-dispatch that action; a destination naming a former team-lead step means return to that checkpoint position and re-run this check there after the rework. `debugging/reproduce_failure` and `debugging/isolate_root_cause` resolve to the `reproduce-failure` action skill and the `isolate_root_cause` checkpoint. A docs-drift destination (`documentation/canonicalize_documents` in the old rulebook) resolves to dispatching the `documentation-update` action skill, which carries the same harvested canonicalization discipline.

| Stage | on_pass → | on_score_below_minimum → | on_failure → | on_missing_evidence → | on_security_gap → |
| --- | --- | --- | --- | --- | --- |
| planning | design/technical_design | planning/resolve_open_questions | debugging/reproduce_failure | planning/gather_requirements | planning/planning_security_scope |
| design | implementation/kickoff_readiness | planning/resolve_open_questions | debugging/reproduce_failure | design/technical_design | design/security_architecture_review |
| implementation | verification/test_evidence_review | design/delivery_slice | debugging/reproduce_failure | implementation/implementation_review | implementation/security_review |
| code_review | verification/test_evidence_review | implementation/implementation_review | **implementation/implementation_review** | code_review/diff_review | code_review/security_pattern_review |
| verification | acceptance/acceptance_audit | implementation/implementation_review | debugging/reproduce_failure | verification/test_evidence_review | verification/security_evidence_review |
| debugging | verification/test_evidence_review | debugging/isolate_root_cause | debugging/reproduce_failure | debugging/reproduce_failure | verification/security_evidence_review |
| acceptance | knowledge_maintenance/detect_drift | verification/verification_review | debugging/reproduce_failure | verification/test_evidence_review | verification/security_evidence_review |
| knowledge_maintenance | acceptance/record_outcome | knowledge_maintenance/detect_drift | debugging/reproduce_failure | knowledge_maintenance/record_maintenance_evidence | verification/security_evidence_review |

Uniform across all stages: `on_pass_with_risks` routes the same as `on_pass` (with risks named); `on_blocked` and `on_material_unknown` route to a required question to the human with `continue_without_answer: false`; `on_docs_drift` routes to documentation canonicalization (`documentation/canonicalize_documents`, except knowledge_maintenance's own, which routes to `knowledge_maintenance/detect_drift`); `on_manual_approval_required` stops for manual approval.

Step-level overrides that beat the stage defaults: `clarify_requirements` and `finalize_promoted_knowledge` route `on_score_below_minimum` back to `design/clarify_requirements` (not planning); `visual_design` routes `on_pass`/`on_pass_with_risks` to **stop_for_manual_approval** — the mandatory human checkpoint before detailed prototypes.

Note the deliberate asymmetry: code_review's `on_failure` returns to `implementation/implementation_review`, not debugging — a failed review means the implementation needs rework, not that a defect needs reproducing.

Also transcribed live: `acceptance` on_pass → knowledge_maintenance, and `knowledge_maintenance` on_pass → `acceptance/record_outcome` — the run's true terminal recording step comes after knowledge maintenance, with `process_retrospective` closing the run after it.

## Journal duty

Each checkpoint's decision is appended to the run journal as it is made (checkpoint name, decision, route taken, one-phrase reason) — the process-retrospective action at the end of the run reads exactly this.
