---
name: code-review
description: "Use when an implementation diff exists and needs review before verification: correctness review against implementation-plan.md, simplification/reuse/efficiency notes, flagging security-sensitive patterns for a dedicated Security Reviewer pass, or deciding code-review readiness (score, transition decision, confirmation that findings were addressed or explicitly deferred with a named owner). This is the Code Review stage — it runs after Implementation produces a diff and before Verification proves behavior; it does not implement code itself, does not re-litigate accepted design decisions from design.md, and does not perform the deep security-architecture review itself (that is the Security Reviewer's own owned surface, routed through this stage's security_pattern_review step, not substituted for it)."
---

# Code Review

Code review reviews an implementation diff — after implementation, before verification — for correctness, reuse/simplification/efficiency, adherence to this project's own conventions, and security-sensitive patterns. It is not a second implementation stage and not a substitute for verification's behavioral proof. Review the diff against the implementation plan it claims to satisfy, not against an idealized rewrite. Flag findings with a concrete failure scenario, not a stylistic preference. Do not re-litigate design decisions already accepted in `design.md` — escalate instead of overriding. Do not report style-only nits as blocking findings. Do not perform a security architecture review yourself — defer to the Security Reviewer. Do not advance to verification with unresolved, unacknowledged findings.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the domain competencies it draws on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could, matching the same anti-drift guarantee already proven for `/plan` and `/design`. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/code-review/stage.yaml"`

## Playbook (live)

The following also governs this stage, including the Inputs/Outputs/Not-Todo-List that scope what "done" means here. It is read live from `skills/code-review/playbook.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/code-review/playbook.md"`

## Bundled competency references

This stage draws on four domain competencies, matching `skills/code-review/playbook.md`'s own Related Documents list — and, confirmed directly against `manifests/execution-role.manifest.yaml` rather than assumed, these four are exactly `code_reviewer`'s own full competency list (`backend`, `frontend`, `testing`, `security` — not a subset), which lines up with `diff_review` being this stage's primary, first step:

- **Backend competency** (`backend.md`) and **Frontend competency** (`frontend.md`) both govern `diff_review` (`code_reviewer` role, with `db_administrator` as a supporting role for schema/migration/query-plan concerns) — whichever surface the diff actually touches.
- **Testing competency** (`testing.md`) governs `diff_review`'s own simplification/reuse/efficiency lens (is the diff's own test coverage adequate, not just does the diff compile) and is also part of `security_reviewer`'s competency list for `security_pattern_review`.
- **Security competency** (`security.md`) governs `security_pattern_review` directly (`security_reviewer` role) and is the competency `diff_review`'s own `code_reviewer` role uses to recognize when a pattern needs routing to that step rather than being adjudicated as an ordinary correctness finding.

Not bundled here: `architecture.md` (part of `security_reviewer`'s and `team_lead`'s own competency lists, but neither `security_pattern_review` nor `review_disposition` needs it as their primary lens — `security_pattern_review`'s primary lens is `security.md` above, and `review_disposition`'s sequencing/scoring job is exactly what the `delivery-governance` and `reasoning` meta-skills below cover); `documentation.md` (`team_lead`'s own competency list for `review_disposition`, same treatment).

### Backend competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/backend.md"`

### Frontend competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/frontend.md"`

### Testing competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/testing.md"`

### Security competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/security.md"`

## Documentation standards (cross-reference)

If the diff under review includes changes to a Markdown Knowledge Object (a competency, stage, playbook, standard, manifest, or similar document — not source code), that portion of the review is governed by the `documentation-standards` meta-skill (`skills/documentation-standards/SKILL.md`) and the `governance` meta-skill's quality-gates content, not by the four domain competencies above. `bin/check-doc-quality-gates.py` already mechanically enforces the checkable subset of those rules on every `Write`/`Edit` — treat a denial from it as a genuine finding, not a tooling glitch to route around.

## Meta-skill references

- **`reasoning`** (`skills/reasoning/SKILL.md`) — load alongside every step: sorting a finding into fact ("this line does X") versus inference ("this probably causes Y") versus recommendation, deciding whether an ambiguous diff genuinely needs a blocking question versus a note, attaching confidence labels to non-obvious findings, and running the self-critique pass before handing the review to Verification.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) — load for `review_disposition`, and treat its Blind Re-Score requirement as mandatory, not optional, for this specific stage. `code-review.stage.yaml`'s own `gate_defaults` define `minimum_score: 80`/`preferred_score: 90`, and `review_disposition`'s own `required_outputs` are literally "code review score," "transition decision," and "confirmation findings were addressed or explicitly deferred with an owner" — exactly the three things `delivery-governance.md`'s own Blind Re-Score section says must come from an independently dispatched `team_lead`-role agent, never the same agent that produced the findings. The role split is not optional: `code_reviewer`'s own `must_not_own` list in `manifests/execution-role.manifest.yaml` explicitly excludes "final accept/reject authority" — a code-review agent that also decides the score and transition is exceeding its own owned surface, not just skipping a nice-to-have step. Dispatch a `code-reviewer`-role agent for findings only, then a separate `team-lead`-role agent — given only those findings, never the diff or the original self-report — for the score, transition decision, and residual risk statement, then record it with `bin/record-blind-rescore.py`. `bin/gate-orchestrate-transition.py`'s own Milestone 3 check denies `review_disposition`'s transition outright if no matching on-disk blind-re-score record exists, or if a recorded blind re-score's transition decision disagrees with what is being requested — this is real, already-merged, already-enforced behavior on this exact stage's exact gate, not a future plan. See `delivery-governance.md`'s own worked example (a real blind re-score that independently found a milestone had never actually run in its target environment, despite a clean self-report) for what this practice catches in practice, not just in theory.
- **`governance`** (`skills/governance/SKILL.md`) — load for the Stage State Gates this stage's own transitions are independently re-checked against (current/next step exists, role exists, required evidence present, blocking questions answered, security evidence present when the diff is security-sensitive).
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — load for how to execute this stage's own steps: narrow, targeted diff reading rather than a full-repository sweep, precision comments tied to specific lines rather than a full-file rewrite of the review, and instantiating a fresh sub-agent per execution role (`code_reviewer`, `security_reviewer`, `team_lead`) rather than continuing one context across all three — this is also the exact mechanism the Blind Re-Score practice above depends on.
- **`exec-plans-standard`** (`skills/exec-plans-standard/SKILL.md`) — load when the slice under review is itself tracked by an ExecPlan's own Concrete Steps and living-document sections.

## Instructions

1. Identify which step of the sequence above applies to the current request. `diff_review` runs first; do not skip to `review_disposition` without it.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — an explicit no-findings record is a valid, required output when there genuinely are none; silence is not.
3. Route anything with security impact to `security_pattern_review` rather than adjudicating it as a correctness finding yourself — `diff_review`'s own role (`code_reviewer`) explicitly must not own deep security-architecture judgment.
4. Do not report style-only nits as blocking findings, and do not re-litigate a design decision already accepted in `design.md` — escalate a genuine disagreement instead of silently overriding it.
5. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
6. Do not finalize `review_disposition`'s score and transition decision without the mandatory blind-re-score record described in the Meta-skill references section above — `bin/gate-orchestrate-transition.py` will deny the transition without one, and skipping it defeats the exact role-boundary protection this stage's own `must_not_own` rule exists to enforce.
7. Do not advance to Verification with unresolved, unacknowledged findings — every finding needs either a fix, or an explicit deferral with a named owner recorded in `review_disposition`'s own output.
8. If you are re-reading this skill after `skills/code-review/stage.yaml`, `skills/code-review/playbook.md`, or any bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
