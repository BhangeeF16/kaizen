---
name: visual-design
description: Use for design tokens, color palette, typography, spacing, iconography, style guides, wireframes, and prototypes for FlockFlow's UI capability. Trigger when producing or updating the design system, Figma wireframes/prototypes, or reviewing visual/brand direction — distinct from `ux.md` (role-aware journeys and permission-aware flows) and `frontend.md` (client architecture and API consumption).
---

# Visual Design Competency

Use this competency for design tokens, color palette, typography, spacing, iconography, style guides, wireframes, and prototypes. This is a visual/creative lens, not a technical-architecture or user-journey lens — those are `architecture.md`/`frontend.md` and `ux.md` respectively.

## When To Load

Load this for:

- Creating or updating design tokens (color, typography, spacing, iconography).
- Creating or updating Figma wireframes or high-fidelity prototypes.
- Reviewing whether a screen's visual treatment matches the confirmed "subtle farm warmth" direction.
- Any change to `capabilities/ui/design-system.md`.

## Required Context

- [UI Requirements](../../product-knowledge/capabilities/ui/requirements.md) — the Cross-Cutting Design Constraint section and its candidate token table are the seed palette; do not invent a fresh direction unprompted.
- [UI ERD](../../product-knowledge/capabilities/ui/erd.md) — screen and actor inventory.
- [UI NFR](../../product-knowledge/capabilities/ui/nfr.md) — records the still-open accessibility-target question; do not assume a WCAG level that hasn't actually been decided.
- [BR-002 Global Domain Conventions](../../product-knowledge/business-rules/BR-002-global-domain-conventions-rules.md) — unit/currency display conventions (PKR, kg, bags, birds, trays) that any screen mockup must render correctly.
- `product-knowledge/capabilities/ui/design-system.md` once it exists — the canonical, created-once artifact. Treat it as living and update it in place; do not recreate it.

## Source Paths To Inspect

- No frontend source exists yet (`@frontend` is empty, per [Source Code Context](../../product-knowledge/references/source-code-context.md)). This competency covers design-only work; it does not authorize writing implementation code.
- The Figma file link recorded in `design-system.md`, once one exists.

## Questions To Challenge

- Does this screen, token, or prototype trace to an approved FR, user story, or acceptance criterion — or is it invented?
- Is a palette or theme change a recorded stakeholder decision, or undocumented drift from the confirmed "subtle farm warmth" direction?
- Is contrast sufficient for the eventual accessibility target — flag this as open rather than assuming a target that hasn't been decided?
- Does a new component variant duplicate an existing shadcn/ui primitive unnecessarily?
- Is every screen designed ahead of its backend contract clearly annotated mock/API-gap, per [UI Requirements — Mock/API-Gap Annotation](../../product-knowledge/capabilities/ui/requirements.md#mockapi-gap-annotation)?

## Common Failure Modes

- Inventing screens or flows with no FR/user-story/acceptance-criterion backing.
- Palette or theme drift with no recorded stakeholder decision behind it.
- Recreating `design-system.md` from scratch instead of updating the existing, once-created artifact.
- Updating `design-system.md` without a recorded HITL (human-in-the-loop) approval first.
- Skipping the mock/API-gap annotation discipline.
- Decorative flourish that contradicts the "operational clarity over decoration" guardrail already recorded in `requirements.md`'s Cross-Cutting Design Constraint.

## Validation Evidence

- Figma file link recorded and current in `design-system.md`.
- Every wireframe/prototype traces to an FR, user story, or acceptance criterion.
- HITL approval recorded with a date before any `design-system.md` update ships.
- Accessibility/contrast considerations are noted even where the final target is still open.

## Related Stages

- [Design Stage](../stages/design.stage.yaml) — `visual_design` and `detailed_prototypes` steps.
