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
  - $root/skills/design/stage.yaml
related:
  - $root/manifests/process.manifest.yaml
  - $root/manifests/execution-role.manifest.yaml
  - $root/skills/_shared/competencies/architecture.md
  - $root/skills/_shared/competencies/security.md
last_updated: 2026-07-18
---

# Design Playbook

## Purpose

Use this playbook when the current stage is `design`.

## The What

Design turns accepted planning inputs into technical boundaries, APIs, data ownership, event contracts, security design, NFR decisions, failure modes, diagrams, and validation strategy.

## The Where

Design outputs — design.md, diagrams, NFR decisions, and validation strategy — live with the feature. System-wide architecture or decision facts belong to another repository; link to them instead of restating their content or folder names here.

## The How

Load `design.stage.yaml`. For an `architecture_change` process (reached through the `change architecture` or `migrate` verbs), do not enter this stage at all until `adr_drafting.adr_review` has approved the drafted ADR — see [ADR Drafting Playbook](adr-drafting.md). For every other process, before any technical design work, run `clarify_requirements`: read the promoted requirement register from planning, and raise any Solution-Architect-specific open question the Business Analyst would not have known to ask — ownership gaps, integration-boundary conflicts, NFR infeasibility, or contradiction with an existing ADR/BR. Ask these interactively with the user and record them in `design.md`; do not start `technical_design` while any of them are unresolved.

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
- `design-system.md` created or updated (UI-bearing capabilities only), with recorded HITL approval.

## Not Todo List

- Do not invent business rules.
- Do not implement code.
- Do not bury decisions without ADR or DEC links.
- Do not proceed if planning is below the stage gate.
- Do not start `technical_design` while a Solution-Architect open question from `clarify_requirements` is unresolved.
- Do not report a knowledge update, milestone, or feature as complete while any promoted document is still in `Requirements` (draft) status.
- Do not recreate `design-system.md` from scratch once it exists for a capability — update it in place.
- Do not let `detailed_prototypes` start before a human has explicitly approved `visual_design`'s output.

## Related Stage

- [Design Stage](../skills/design/stage.yaml)

## Related Documents

- [Architecture Competency](../skills/_shared/competencies/architecture.md)
- [Security Competency](../skills/_shared/competencies/security.md)
- [Reasoning Competency](../skills/reasoning/reasoning.md)
- [Documentation Standard](../skills/documentation-standards/documentation-standard.md)
