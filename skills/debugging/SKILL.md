---
name: debugging
description: "Use when something that used to work (or should work) is broken and needs to be fixed — a failing test, a stack trace, a reproducible bug report, a command that errors out, behavior that diverges from what the accepted design or requirements say it should do. Covers reproducing or inspecting the failure, isolating a root-cause hypothesis, applying the smallest correct fix, and verifying the fix actually closes the failure path. This is the Debugging stage — it is NOT for a production incident with blast-radius/severity/urgency dynamics (that is the separate Incident stage, `incident`, which starts with severity classification and allows a temporary mitigation before root cause is known); it is NOT for building new behavior (Implementation's job) or gathering new requirements (Planning's job); use it for an existing, already-scoped piece of behavior that is not working correctly."
---

# Debugging

Debugging reproduces a failure, isolates the cause, applies the smallest correct fix, and verifies that the failure does not recur. Form one hypothesis at a time, test it, then fix — do not rewrite a subsystem because a narrow failure is frustrating, and do not guess at a fix without first reproducing or directly inspecting the failure.

Debugging evidence — reproduction output, the root-cause hypothesis, the fix, and regression validation — lives in the active implementation plan, validation audit, or issue notes for the feature being debugged, not in this plugin.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the domain competencies it draws on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/debugging/stage.yaml"`

## Playbook (live)

The following also governs this stage, including the Inputs/Outputs/Not-Todo-List that scope what "done" means for `debugging`. It is read live from `skills/debugging/playbook.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/debugging/playbook.md"`

## Bundled competency references

This stage draws on three domain competencies, each self-declaring `debugging` under its own "Related Stages" section and each matched to a step's `role` via `manifests/execution-role.manifest.yaml`'s role-to-competency mapping — not assumed equally relevant to all five steps:

- **Testing competency** (`testing.md`) is the most central: it governs `reproduce_failure` and `verify_fix` directly (both run under the `qa_engineer` role, whose competency list is `testing, business_analysis, operations, security`) and is also one of `isolate_root_cause`'s own competencies (`team_lead`: `architecture, testing, documentation, delivery_governance`). It supplies the "prove behavior, don't just claim it" discipline this stage's own playbook leans on directly (reproduce first, verify last).
- **Backend competency** (`backend.md`) governs `apply_minimal_fix` directly (`backend_developer`: `backend, testing, security`) — the step that actually writes the fix.
- **Operations competency** (`operations.md`) governs the runtime/infrastructure side of `reproduce_failure` and `verify_fix` (`operations` is one of `qa_engineer`'s own competencies) — relevant specifically when the failure is a Docker Compose, broker, retry/DLQ, or runtime-readiness symptom rather than a pure application-logic one.

Not bundled here, and why: `business_analysis.md` and `architecture.md` are technically on `qa_engineer`'s and `team_lead`'s own competency lists respectively, but neither is this stage's primary lens — `architecture.md` belongs to the Design stage's own bundled competency set (`skills/design/SKILL.md`), and `business-analysis.md` to Planning's. `security.md` touches `qa_engineer` and `backend_developer`, but this stage has no dedicated `security_reviewer` step of its own — a security-sensitive failure escalates via `on_security_gap` to `verification`'s `security_evidence_review` step instead of being resolved inside `debugging`. `documentation.md` is `documentation_steward`'s own competency for `record_debugging_evidence`, but the actual formatting/lifecycle rules that step needs belong to the `documentation-standards` meta-skill referenced below, not a bundled competency file.

### Testing competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/testing.md"`

### Backend competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/backend.md"`

### Operations competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/operations.md"`

## Meta-skill references

- **`reasoning`** (`skills/reasoning/SKILL.md`) — load it alongside whichever domain competency above the current step calls for; it is not optional for this stage or any other. Use it specifically when deciding whether an unexplained symptom is genuinely material enough to trigger `blocking_unknown_action`'s `ask_user_required_question`, and for the self-critique pass before reporting `isolate_root_cause`'s hypothesis as confirmed rather than plausible.
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — two of its rules apply directly to this stage's own shape, not just generically: "Use Scripts Where You Can" (a repeated reproduction sequence, a log-grep, a targeted test filter — write or reuse a script instead of manually re-running the same commands across hypotheses), and "Lazy File Reading" (`isolate_root_cause` frequently means reading a large, unfamiliar file — read the relevant range, not the whole file, unless the whole file is actually needed to see the bug). Its "Sub-agents Instance Per Role" rule also applies if `reproduce_failure` (qa_engineer), `apply_minimal_fix` (backend_developer), and `verify_fix` (qa_engineer) end up run by different role identities in the same session.
- **`governance`** (`skills/governance/SKILL.md`) — `record_debugging_evidence`'s own gate (`on_missing_evidence` loops back to `reproduce_failure`) is exactly the kind of "required evidence present" check `skills/governance/quality-gates.md`'s Stage State Gates section describes; load this skill when deciding whether the recorded evidence is actually sufficient to close the loop, not just present.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) — this stage's state (current step, role, result) is read at entry and written at every transition the same as every other stage; load this skill for the state-contract mechanics themselves, not just the debugging-specific content above.
- **`documentation-standards`** (`skills/documentation-standards/SKILL.md`) — only if `record_debugging_evidence` creates or edits a Markdown Knowledge Object (not just appending to an existing plan) — front matter, `type`/`status`, and link formatting rules belong to that meta-skill, not a paraphrase here.

## Instructions

1. Identify which step of the sequence above applies to the current request. Do not skip to `apply_minimal_fix` without first reproducing or directly inspecting the failure in `reproduce_failure` — a fix attempted without reproduction evidence is a guess, not a fix.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — do not skip an output because it seems redundant or the answer seems obvious.
3. Form one root-cause hypothesis at a time in `isolate_root_cause`. Test it before committing to `apply_minimal_fix`. Do not chain multiple untested hypotheses together and fix all of them at once — if the first hypothesis is wrong, the rest of the fix may be solving the wrong problem.
4. Keep `apply_minimal_fix` minimal: the smallest change that correctly addresses the demonstrated root cause, not an opportunistic rewrite of the surrounding code. A broad rewrite as the first fix is explicitly on this stage's own Not Todo List.
5. Do not report `verify_fix` as passing on a flaky or intermittent failure path — if the same failure path cannot be reliably reproduced as fixed, that is itself a finding to record, not something to paper over.
6. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
7. If you are re-reading this skill after `skills/debugging/stage.yaml`, `skills/debugging/playbook.md`, or any bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
