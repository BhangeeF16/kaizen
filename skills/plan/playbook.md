---
id: GUIDE-PLAYBOOK-PLANNING
title: "[GUIDE] Planning Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - planning
  - requirements
  - business-analysis
depends_on:
  - $root/skills/plan/stage.yaml
related:
  - $root/manifests/process.manifest.yaml
  - $root/manifests/execution-role.manifest.yaml
  - $root/skills/_shared/competencies/business-analysis.md
  - $root/skills/_shared/competencies/security.md
last_updated: 2026-07-18
---

# Planning Playbook

## Purpose

Use this playbook when the current stage is `planning`.

## The What

Planning establishes the problem, users, scope, functional requirements, nonfunctional discovery questions, business rules, acceptance criteria, assumptions, and required follow-up questions.

## The Where

Planning outputs — planning.md, the requirement register, and open questions — live with the feature. Resolved rows are promoted to their canonical destination in another repository; do not restate that repository's folder names here.

## The How

Load `planning.stage.yaml`, then execute the current step. Separate facts, inferences, recommendations, and open questions. Ask a required question when a material assumption is unknown.

When the request is an enhancement to an existing capability rather than a new one, start `gather_requirements` by reading that capability's current `requirements.md` and `design.md` in full before proposing anything new — the requirement register's job is to capture what changes, not to restate what doesn't.

When a process run is active, update the target README's `## Status` block along with the related SDLC artifact.

### Process Variants

The `planning` stage is shared across processes; which of its steps actually run, and where they lead, depends on which process invoked it:

- **`development` / `discovery`** — run the full step sequence: `gather_requirements` → `planning_security_scope` → `resolve_open_questions` → `promote_to_product_knowledge` → `planning_review`, then continue into `design`, where Solution Architect's `clarify_requirements` and `finalize_promoted_knowledge` steps close out the requirements before `technical_design` starts. `enhance` and `refactor` requests run this exact same sequence (they route to the `development` process) — only the entry framing above differs, not the steps.
- **`knowledge_update`** — a requirement update with no feature slice, technical design, or implementation attached. Run only `gather_requirements` → `resolve_open_questions` → `promote_to_product_knowledge` from this stage, then only `clarify_requirements` → `finalize_promoted_knowledge` from `design.stage.yaml`. Do not run `planning_security_scope`, `planning_review`, `technical_design`, or anything past it. See [Design Playbook](design.md) for the Solution Architect half of this flow.
- **`architecture_change`** (reached through the `change architecture` or `migrate` verbs) — run the full `development` step sequence through `planning_review`, but once `planning_review` passes, continue to `adr_drafting.draft_adr` next, not directly to `design.technical_design`. Do not enter `design.clarify_requirements` until `adr_review` has approved the drafted ADR. See [ADR Drafting Playbook](adr-drafting.md).

### Draft Until Solution Architect Clears It

`promote_to_product_knowledge` files every resolved requirement into its canonical folder, but with lifecycle status `Requirements` (draft), never `Approved`. A draft document is not yet product truth — it is Business Analyst's structured proposal, filed where it will live, awaiting Solution Architect review. Do not treat a promoted-but-not-finalized document as canonical, and do not report the knowledge update as done at this point: that only happens once `finalize_promoted_knowledge` (in the design stage) flips the status to `Approved`.

## Inputs

- User request or product prompt.
- Existing capability knowledge.
- Relevant feature documents.

## Outputs

- Planning document or updated feature README.
- Requirement register — every atomic requirement/rule/decision/story extracted from the request, classified by canonical destination, each row carrying a status of `draft` / `questioned` / `resolved` / `promoted`.
- Functional requirements.
- Business rules or links to canonical business rules.
- Acceptance criteria.
- Open questions.
- Target README `## Status` block update, including the `Blocking Questions` field (see [Delivery Governance](../skills/delivery-governance/delivery-governance.md)).

## Not Todo List

- Do not finalize technical architecture.
- Do not start implementation.
- Do not hide unknowns behind assumptions.
- Do not move to design below the minimum stage score.
- Do not move to design while any requirement-register row is still `draft` or `questioned`.

## Related Stage

- [Planning Stage](../skills/plan/stage.yaml)

## Related Documents

- [Execution Roles](../manifests/execution-role.manifest.yaml)
- [Business Analysis Competency](../skills/_shared/competencies/business-analysis.md)
- [Reasoning Competency](../skills/reasoning/reasoning.md)
- [Documentation Standard](../skills/documentation-standards/documentation-standard.md)
