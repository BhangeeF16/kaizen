---
name: design
description: "Use when accepted planning/requirements output needs to become technical design: producing or reviewing design.md, API/data/messaging/integration boundaries, NFR tradeoffs, security architecture review, Mermaid sequence/state/component/deployment diagrams, ADR impact analysis, testability review, or a delivery-slice/readiness decision — always after requirements have been promoted, never before. Also use for UI-bearing design-system and high-fidelity prototype work (visual_design, detailed_prototypes) once requirements are finalized. This is the Design stage — it does not gather requirements (Planning's job, before this stage starts) and does not write implementation code (Implementation's job, after this stage passes); it turns accepted requirements into the technical shape implementation will follow."
---

# Design

Design turns accepted planning inputs into technical boundaries, APIs, data ownership, event contracts, security design, NFR decisions, failure modes, diagrams, and validation strategy. It does not invent business rules the requirements didn't state, and it does not implement code — both are explicitly out of scope for this stage.

Design outputs — design.md, diagrams, NFR decisions, and validation strategy — live with the feature being designed, not in this plugin. Architecture or decision facts that are system-wide, rather than feature-local, belong to another repository; link to them instead of restating their content here.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage are defined below. This content, and the two domain competencies this stage draws on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could (this is exactly the failure this plugin conversion exists to close: a prior hand-written `/design` command listed 5 of this stage's real 9 steps). Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/stages/design.stage.yaml"`

## Playbook (live)

The following also governs this stage, including when `visual_design`/`detailed_prototypes` apply versus are skipped, the mandatory human-in-the-loop checkpoint on the design system, and the Inputs/Outputs/Not-Todo-List that scope what "done" means for this stage. It is read live from `playbooks/design.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/playbooks/design.md"`

## Bundled competency references

This stage draws primarily on two domain competencies. Both are bundled as real reference files inside this skill's own folder (`references/architecture-competency.md`, `references/business-analysis-competency.md`) — matching the `init-workspace` skill's precedent of bundling supporting files under its own directory rather than assuming they exist elsewhere. Each bundled file is itself a one-line live-injection of its source competency, for anyone who opens it directly or `cat`s it from a shell. That said, Claude Code's own dynamic-content substitution (the `` !`command` `` syntax) resolves only over the SKILL.md file actually being invoked as a skill — it does not recursively re-resolve a nested injection line inside a file that SKILL.md merely points to. So this skill does not depend on that indirection: both competencies' real, current content is injected directly below, in this same file, guaranteeing the anti-drift property regardless of how the bundled reference files are opened.

Not every one of the 9 steps above draws on both competencies equally:

- **Architecture competency** (`architecture.md`) governs `clarify_requirements` and `technical_design` directly (both run under the `solution_architect` role) and materially informs the Solution-Architect side of `finalize_promoted_knowledge`. It is not the primary competency for `visual_design`, `detailed_prototypes` (both `ui_ux_developer`), `security_architecture_review` (`security_reviewer`), or `testability_review` (`qa_engineer`) — those draw on competencies not yet bundled here (UX/visual-design, security, testing respectively; each becomes its own stage skill's bundled reference under Milestone 3 of the parent migration plan).
- **Business Analysis competency** (`business-analysis.md`) governs the `business_analyst` supporting-role side of `finalize_promoted_knowledge` specifically — confirming promoted requirements are genuinely ready to flip from `Requirements` (draft) to `Approved`, not re-litigating requirements gathering itself (that already happened in Planning). It is not the primary competency for any of the other 8 steps.
- `delivery_slice` and `design_review` (both `team_lead`) draw on delivery-governance judgment — the `delivery-governance` competency is explicitly cross-cutting (applies to every stage, not one) and is its own meta-skill (`skills/delivery-governance/SKILL.md`, built in Milestone 2 of the parent migration plan), not a file bundled into this single stage skill. Load it explicitly for those two steps rather than bundling it here.

### Architecture competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/architecture.md"`

### Business Analysis competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/business-analysis.md"`

## Documentation standards (cross-reference)

`technical_design` requires Mermaid diagrams (sequence, state, component, or deployment) whenever they clarify ordering, ownership, retry, idempotency, or trust boundaries — and this stage's own playbook and architecture competency above both point at diagram-formatting rules. Those rules belong to the `documentation-standards` meta-skill (built in Milestone 2 of `2026-07-20-plugin-full-content-migration.md`, `skills/documentation-standards/SKILL.md`, live-injecting `standards/documentation-standard.md`). Load it alongside this skill whenever `technical_design`, `security_architecture_review`, or any other step here produces a diagram, formats a cross-reference or table, or references document lifecycle status — do not paraphrase its rules from memory; invoke it the same way this skill invokes itself. The `governance` meta-skill (`skills/governance/SKILL.md`) is the companion reference for canonical-ownership and acceptance-gate questions this stage's `design_review` step raises, and the `delivery-governance` meta-skill (`skills/delivery-governance/SKILL.md`) governs the state-contract read/write that `delivery_slice` and `design_review` (`team_lead`) rely on.

## Instructions

1. Identify which step of the sequence above applies to the current request. Do not skip straight to `technical_design` — `clarify_requirements` and `finalize_promoted_knowledge` must run (and pass) first, per the stage definition's own `required_inputs`.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — do not skip an output because it seems redundant or the answer seems obvious.
3. Respect every `security_checks` entry on `technical_design` (`auth_boundary_review`, `tenant_isolation_review`, `owasp_asvs_mapping`) — these are part of this stage's own job, confirmed (not just deferred) before `security_architecture_review` runs.
4. Treat `visual_design`'s `on_pass`/`on_pass_with_risks` transition to `stop_for_manual_approval` as a hard stop, not a formality: do not let `detailed_prototypes` begin until a human has explicitly approved the design system and wireframes. This is the one hardcoded, non-negotiable human-approval checkpoint this stage has — the Architecture competency above generalizes the same pattern into its own "Materiality Triggers" for Solution-Architect work, and the Business Analysis competency does the same for Business-Analyst work.
5. When `blocking_unknown_action`, a step's own transition rule, or a Materiality Trigger from either bundled competency calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
6. Do not report `finalize_promoted_knowledge` as complete while any promoted document is still in `Requirements` (draft) status, and do not advance to `technical_design` while a Solution-Architect open question from `clarify_requirements` is unresolved.
7. If you are re-reading this skill after `stages/design.stage.yaml`, `playbooks/design.md`, or either bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
