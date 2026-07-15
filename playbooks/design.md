---
id: GUIDE-PLAYBOOK-DESIGN
title: "[GUIDE] Design Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - design
  - architecture
  - security
depends_on:
  - $root/stages/design.stage.yaml
related:
  - $root/manifests/process.manifest.yaml
  - $root/manifests/execution-role.manifest.yaml
  - $root/competencies/architecture.md
  - $root/competencies/security.md
last_updated: 2026-07-15
---

# Design Playbook

## Purpose

Use this playbook when the current stage is `design`.

## The What

Design turns accepted planning inputs into technical boundaries, APIs, data ownership, event contracts, security design, NFR decisions, failure modes, diagrams, and validation strategy.

## The Where

Design outputs — design.md, diagrams, NFR decisions, and validation strategy — live with the feature. System-wide architecture or decision facts belong to another repository; link to them instead of restating their content or folder names here.

## The Who

Primary role: Solution Architect. Supporting roles: Security Reviewer, QA Engineer, DevOps Engineer, Backend Developer, Frontend Developer, Team Lead, UI/UX Developer (for capabilities/features with a client-facing UI surface).

## The How

Load `design.stage.yaml`. Before any technical design work, run `clarify_requirements`: read the promoted requirement register from planning, and raise any Solution-Architect-specific open question the Business Analyst would not have known to ask — ownership gaps, integration-boundary conflicts, NFR infeasibility, or contradiction with an existing ADR/BR. Ask these interactively with the user and record them in `design.md`; do not start `technical_design` while any of them are unresolved.

Once every raised question is resolved, run `finalize_promoted_knowledge`: flip each promoted document's lifecycle status from `Requirements` (draft) to `Approved`, mark the requirement-register rows `finalized`, and set the target README's `## Status` block `Result` to `pass`/`pass_with_risks` with `Blocking Questions` confirmed empty. Only after this step has run is a promoted requirement actual product knowledge, not a draft. This is also the step where the `knowledge_update` process (see [Planning Playbook](planning.md#process-variants)) reaches completion — it runs `clarify_requirements` and `finalize_promoted_knowledge` and stops there, never entering `technical_design`.

For capabilities or features with a client-facing UI surface in scope, run `visual_design` next: the UI/UX Developer produces or updates `design-system.md` (design tokens, palette, typography, spacing, iconography, style guide, Figma file link) and a wireframe index, seeded from any existing candidate tokens already recorded in that capability's `requirements.md`. Do not proceed to `detailed_prototypes` until a human has explicitly approved the design system and wireframes (the stage's `on_manual_approval_required` / `stop_for_manual_approval` hook) — this is a mandatory human-in-the-loop checkpoint, not a self-certified pass. Only after that approval does the UI/UX Developer produce high-fidelity prototypes tracing to FR/user-story/acceptance-criteria, annotating any screen that has no backend contract yet as mock/API-gap. `technical_design` (below) then designs against the approved prototypes rather than guessing at screen shape.

Once verified and clarified, produce technical design. Use Mermaid diagrams where sequence, state, or integration behavior needs precision.

When a process run is active, update the target README's `## Status` block along with the related SDLC artifact.

## Inputs

- Accepted planning output.
- Capability knowledge.
- Architecture and decision docs.
- Security and NFR requirements.
- Existing `design-system.md`, when the capability already has one (never recreate it from scratch).

## Outputs

- Technical design.
- Data and integration contracts.
- Security review notes.
- Sequence/component/deployment diagrams where useful.
- Every promoted requirement's lifecycle status finalized from `Requirements` to `Approved`.
- Validation strategy.
- Stage-state update.
- `design-system.md` created or updated (UI-bearing capabilities only), with recorded HITL approval.

## Todo List

- Read the promoted requirement register; raise Solution-Architect open questions against it before designing anything.
- Resolve every raised question interactively with the user and record the resolution in `design.md`.
- Once resolved, run `finalize_promoted_knowledge`: flip each promoted document's status to `Approved` and mark the register rows `finalized`.
- For UI-bearing work: produce/update the design system and wireframes, stop for human approval, then produce detailed prototypes tracing to FR/user-story/acceptance-criteria.
- Confirm bounded-context ownership.
- Define API/event/message contracts.
- Identify data persistence changes.
- Define security and authorization checks.
- Identify NFR risks.
- Add sequence diagrams for multi-step interactions.
- Define implementation slices.

## Not Todo List

- Do not invent business rules.
- Do not implement code.
- Do not bury decisions without ADR or DEC links.
- Do not proceed if planning is below the stage gate.
- Do not start `technical_design` while a Solution-Architect open question from `clarify_requirements` is unresolved.
- Do not report a knowledge update, milestone, or feature as complete while any promoted document is still in `Requirements` (draft) status.
- Do not recreate `design-system.md` from scratch once it exists for a capability — update it in place.
- Do not let `detailed_prototypes` start before a human has explicitly approved `visual_design`'s output.

## Evidence Required

- Design traces back to planning outputs.
- Solution-Architect open questions were raised against the requirement register and every one is resolved (or a written statement that none were raised).
- Every promoted document's status was actually flipped to `Approved` in the file itself, not just claimed complete elsewhere.
- Security and NFR concerns are explicit.
- Diagrams match the described flow.
- Implementation can be sliced without changing product scope.

## Stop Conditions

- Ownership of data or behavior is unclear.
- Security model is materially unknown.
- Design requires a decision without an ADR or DEC.
- Validation strategy cannot prove the design.
- A Solution-Architect open question about the accepted requirements is unresolved.
- A promoted document remains in draft status after `finalize_promoted_knowledge` was reported complete.
- A UI-bearing capability's wireframe or prototype has no FR/user-story/acceptance-criterion to trace to.
- A `design-system.md` update is about to ship without a recorded HITL approval.

## Related Stage

- [Design Stage](../stages/design.stage.yaml)

## Related Documents

- [Architecture Competency](../competencies/architecture.md)
- [Security Competency](../competencies/security.md)
- [Documentation Standard](../standards/documentation-standard.md)
