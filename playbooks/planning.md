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
  - $root/ai-orchestration/stages/planning.stage.yaml
related:
  - $root/ai-orchestration/manifests/process.manifest.yaml
  - $root/ai-orchestration/manifests/execution-role.manifest.yaml
  - $root/ai-orchestration/competencies/business-analysis.md
  - $root/ai-orchestration/competencies/security.md
last_updated: 2026-07-14
---

# Planning Playbook

## Purpose

Use this playbook when the current stage is `planning`.

## The What

Planning establishes the problem, users, scope, functional requirements, nonfunctional discovery questions, business rules, acceptance criteria, assumptions, and required follow-up questions.

## The Where

Capability-wide facts belong in `capabilities/<capability>/`. Durable domain truths belong in `business-rules/`.

## The Who

Primary role: Business Analyst. Supporting roles: UX Designer, Security Reviewer, Team Lead, Documentation Steward.

## The How

Load `planning.stage.yaml`, then execute the current step. Separate facts, inferences, recommendations, and open questions. Ask a required question when a material assumption is unknown.

When a process run is active, update the target README's `## Status` block along with the related SDLC artifact.

### Process Variants

The `planning` stage is shared across processes; which of its steps actually run depends on which process invoked it:

- **`development` / `discovery`** — run the full step sequence: `gather_requirements` → `planning_security_scope` → `resolve_open_questions` → `promote_to_product_knowledge` → `planning_review`, then continue into `design`, where Solution Architect's `clarify_requirements` and `finalize_promoted_knowledge` steps close out the requirements before `technical_design` starts.
- **`knowledge_update`** — a requirement update with no feature slice, technical design, or implementation attached. Run only `gather_requirements` → `resolve_open_questions` → `promote_to_product_knowledge` from this stage, then only `clarify_requirements` → `finalize_promoted_knowledge` from `design.stage.yaml`. Do not run `planning_security_scope`, `planning_review`, `technical_design`, or anything past it. See [Design Playbook](design.md) for the Solution Architect half of this flow.

### Draft Until Solution Architect Clears It

`promote_to_product_knowledge` files every resolved requirement into its canonical folder, but with lifecycle status `Requirements` (draft), never `Approved`. A draft document is not yet product truth — it is Business Analyst's structured proposal, filed where it will live, awaiting Solution Architect review. Do not treat a promoted-but-not-finalized document as canonical, and do not report the knowledge update as done at this point: that only happens once `finalize_promoted_knowledge` (in the design stage) flips the status to `Approved`.

## Inputs

- User request or product prompt.
- Existing capability knowledge.
- Relevant feature documents.
- Current stage state when present.

## Outputs

- Planning document or updated feature README.
- Requirement register — every atomic requirement/rule/decision/story extracted from the request, classified per [Documentation Standard](../standards/documentation-standard.md#canonical-ownership-rules)'s ownership table (business-rules/, decisions/, capabilities/, architecture/, user-stories/), each row carrying a status of `draft` / `questioned` / `resolved` / `promoted`.
- Functional requirements.
- Business rules or links to canonical business rules.
- Acceptance criteria.
- Open questions.
- Stage-state update, including the target README's `Blocking Questions` field (see [Delivery Governance](../../.claude/skills/delivery-governance/SKILL.md)).

## Todo List

- Identify actors and permissions.
- Identify business process steps.
- Capture functional requirements.
- Capture NFR discovery questions.
- Capture functional security needs.
- Write acceptance criteria.
- Break the request into atomic requirement-register rows and classify each one's destination folder — do not leave classification implicit in planning.md prose.
- Ask every question a row's classification or content raises, interactively with the user and recorded in planning.md, before moving a row past `questioned`.
- Once every row is `resolved`, promote each one: create or update the file in its destination canonical folder and that folder's README index, then mark the row `promoted`.
- Link canonical owners instead of duplicating content.

## Not Todo List

- Do not finalize technical architecture.
- Do not start implementation.
- Do not hide unknowns behind assumptions.
- Do not move to design below the minimum stage score.
- Do not move to design while any requirement-register row is still `draft` or `questioned`.
- Do not leave a resolved row unfiled in `product-knowledge/` — a resolved requirement that never reaches its canonical folder is not done.

## Evidence Required

- Requirements are traceable to user/business need.
- Every requirement-register row has an explicit classification and destination path.
- Open questions are explicit, and none remain unresolved.
- Every `resolved` row has been promoted into its canonical folder with the folder's README index updated.
- Acceptance criteria are testable.
- Canonical links resolve.

## Stop Conditions

- A required business rule is unknown.
- Actor or permission model is ambiguous.
- Acceptance criteria cannot be tested.
- The user has not answered a required material question.
- Any requirement-register row is unresolved (`draft` or `questioned`).
- A `resolved` row has not been promoted into its canonical `product-knowledge/` folder.

## Related Stage

- [Planning Stage](../stages/planning.stage.yaml)

## Related Documents

- [Execution Roles](../manifests/execution-role.manifest.yaml)
- [Business Analysis Competency](../competencies/business-analysis.md)
- [Documentation Standard](../standards/documentation-standard.md)
