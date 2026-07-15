---
id: GUIDE-DOCUMENTATION-GOVERNANCE
title: "[GUIDE] Documentation Governance"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - governance
depends_on:
  - $root/ai-orchestration/README.md
related:
  - $root/README.md
last_updated: 2026-07-09
---

# Documentation Governance

## Purpose

This guide defines how this documentation stays trustworthy as the system changes. Every Markdown file in `$root/` is a Knowledge Object with one owner, one type, one lifecycle status, and a clear maintenance responsibility.

## Canonical Ownership

[Repository Manifest](../../repository.manifest.yaml) is the sole canonical registry of which folder owns which knowledge area. Do not restate that list here; if it drifts from this document's "Ownership Boundaries" table below, `repository.manifest.yaml` wins for location and this table wins for Owns/Must Not Own semantics.

## Lifecycle Rules

Use these statuses consistently: `Idea`, `Discovery`, `Requirements`, `Design`, `Approved`, `Implementation`, `Completed`, `Deprecated`, and `Archived`.

Do not mark a document `Completed` unless its acceptance evidence exists. Do not mark a document `Archived` unless active navigation no longer depends on it.

## Status Synchronization

Before marking implementation or documentation work `Completed`, update every directly related canonical owner. At minimum, check the feature README or implementation plan, readiness summaries, relevant capability docs, relevant architecture or decision docs, references, maps, manifests, and quick-load entrypoints touched by the change.

Do not copy full evidence into every summary document. Summary documents should state the current status, date, and link to the completed implementation plan evidence.

## Stage State Drift

The target README's `## Status` block must be updated with the same change set as the documents or implementation evidence that caused the transition. Review related canonical owners before marking a stage step complete.

If a README `## Status` block says a feature advanced but the related documents, evidence, or canonical owners were not updated, treat the status as stale and route the work to the documentation stage.

## Diagram Governance

Mermaid sequence diagram rules are owned by [Documentation Standard](../standards/documentation-standard.md#mermaid-sequence-diagram-rules). Feature and architecture docs that involve cross-capability workflows, messaging, orchestration, authorization evaluation, external providers, or multi-service state changes must include the required sequence diagram or record why prose is clearer.

## Ownership Boundaries

| Owner                               | Owns                                                                              | Must Not Own                                        |
| ----------------------------------- | --------------------------------------------------------------------------------- | --------------------------------------------------- |
| `product-knowledge/business-rules/` | domain truths, business policies, business invariants                             | framework choices, broker choices, deployment rules |
| `product-knowledge/architecture/`   | system shape, technical boundaries, messaging, persistence, security architecture | feature task lists, volatile test evidence          |
| `product-knowledge/decisions/`      | why a choice was made or rejected                                                 | mutable task checklists                             |
| `product-knowledge/references/`     | stable contracts, catalogs, source aliases, integration references                | broad design rationale                              |
| `ai-orchestration/`                 | standards, governance, playbooks, review procedures                               | product facts or bounded-context business rules     |

## Knowledge Layers And Reference Direction

This knowledge base has two layers. Every folder in the Ownership Boundaries table above belongs to exactly one of them.

- **Project Knowledge** (`product-knowledge/`, containing `architecture/`, `business-rules/`, `capabilities/`, `decisions/`, `user-stories/`, `references/`): durable product/domain facts. Non-portable — specific to this product.
- **Guides** (`ai-orchestration/`): AI-agent operating instructions only — process, standards, templates, governance. Portable — must contain no product facts, brand name, or tech-stack specifics.

FlockFlow currently has no Progress Tracking documentation layer.

Reference direction:

- A Project Knowledge document references other Project Knowledge documents only. The narrative status of a Project Knowledge document must be self-contained.
- A Guides document's own definitional content — its procedures, required outputs, or rules — must not depend on a specific Project Knowledge document to complete its meaning; that content must be self-contained within Guides. A Guides document whose job is context-loading order or navigation (for example, `README.md`) may still name or link to Project Knowledge indexes as loading targets for the broader task — that is instructing the agent where to go next, not the Guides document depending on that content for its own definition.

Update timing:

- Project Knowledge updates when a feature slice reaches acceptance and touches a fact it owns, during the `documentation` stage's `canonicalize_documents` step or the `knowledge_maintenance` stage's canonical fact sync check.
- Guides updates when the operating process or governance itself changes, independent of any single feature.

## Capability Doc / Business Rule Split

A capability doc (`product-knowledge/capabilities/<name>/overview.md`) must not restate a business rule's rule statements. Link to the owning `BR-###` instead. A capability doc keeps:

- a bounded-context model list (the aggregates/records it owns);
- an ownership boundary (what this capability does, and what it hands off to another capability);
- a self-contained "Achieved / To Do / Not To Do" status summary, written in the capability doc's own prose.

## Business Rule And Engineering Rule Split

| Rule Type                                                       | Destination                                                                                          |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Actual domain or business rule                                  | `product-knowledge/business-rules/` and relevant capability docs                                     |
| Durable technical decision                                      | `product-knowledge/decisions/` ADR or DEC                                                            |
| System boundary, messaging, persistence, or security constraint | `product-knowledge/architecture/`                                                                    |
| Coding or engineering preference specific to this product       | `product-knowledge/architecture/` (e.g. `services.md`, `messaging.md`, `authentication.md` by topic) |
| Documentation rule                                              | `ai-orchestration/standards/documentation-standard.md`                                               |
| Delivery or test acceptance rule                                | `ai-orchestration/governance/quality-gates.md`                                                       |

"No MassTransit", "no controllers", and "Kafka commands are non-replayable by default" are engineering constraints, not business rules.

## Review Triggers

Run documentation review when:

- a feature slice is accepted or rejected
- an ADR/DEC changes
- a capability changes ownership, API surface, data model, messaging behavior, or auth behavior
- shared-library boundaries change
- manifests, maps, or README/AGENTS files change
- summary documents are moved, reduced, or canonicalized

## Stale Document Handling

When a document is stale:

1. Identify the canonical owner.
2. Move or summarize unique content into the owner.
3. Replace stale content with a pointer to the canonical owner or delete it after canonicalization.
4. Update incoming links.
5. Refresh vector indexes.

Do not preserve stale content just because it is large. Do not delete content until its canonical owner is confirmed.

## No Archive Directory Policy

The knowledge base does not maintain a documentation `archive/` directory. Retired documents are deleted only after unique knowledge is moved into the correct canonical owner.

Historical rationale that must remain discoverable belongs in `decisions/`, the relevant implementation plan retrospective, or the current canonical owner. Active docs must not point to missing `archive/` paths.

Product-domain statuses such as "Archived vendor" or "Archived employee" are allowed when they describe business state. Do not remove domain status language while cleaning documentation archive paths.

## Vector Refresh Policy

Refresh vector indexes after meaningful documentation or source changes. Generated vector files are not hand-edited.

Exact validation evidence belongs in the completed implementation plan's `Outcomes & Retrospective` or evidence section. Readiness summaries may link to that evidence, but must not duplicate volatile command output or test counts unless the document is explicitly a dated snapshot.

## Portable Path Policy

Documentation must be portable across workstations. Use Markdown links for prose references to documentation, reference-style links for repeated documentation references, and anchors for stable sections. Plain paths are allowed only in command examples, validation scans, source-code entrypoint lists, or alias documentation. Do not write Windows drive-root paths, user-profile paths, or Unix home paths anywhere under `$root/`, including generated vector indexes. Historical references should use repository-relative paths or symbolic labels such as "external reference checkout".

Source-root references use aliases: `@backend` for backend source, `@frontend` for frontend source, and `@product-knowledge` for the requirement knowledge base. [Source Code Context](../../product-knowledge/references/source-code-context.md) owns the alias vocabulary. This keeps documentation stable even if local checkout names or folder names change. New executable command examples should prefer a stated working directory and relative command paths; if an existing command uses an alias, the executor must resolve the alias before running it.

## Acceptance Playbook

Before accepting documentation work, record:

- assumptions made
- missing dependencies
- edge cases and failure modes
- alternative designs considered
- validation commands and results
- residual risks and open questions

Use [Acceptance Playbook](../playbooks/acceptance.md) for the full audit shape.

## Examples

Good governance behavior:

- move a repeated cross-cutting technical rule into the architecture doc and the relevant decision record, then summarize it in the referencing feature/capability document
- delete a superseded standard only after its useful rules are consolidated into the active canonical standard and the deletion rationale is recorded in the implementation plan
- update `repository.manifest.yaml` when a new architecture document becomes canonical

Bad governance behavior:

- copying a full ADR into a feature README
- creating a business rule for "no controllers"
- leaving removed summary documents as required context after their content has been canonicalized

## Anti-Patterns

- treating summary documents as source of truth
- creating many shallow files to appear organized
- moving files without updating incoming links
- adding local absolute paths anywhere under `$root/`
- recreating a documentation `archive/` directory without an approved plan
- skipping vector refresh after broad documentation changes

## Validation Checks

- active Markdown has YAML front matter
- manifest paths resolve
- metadata type/status values are allowed
- no local absolute paths exist under `$root/`
- no duplicate canonical owners exist for the same topic
- no active documentation `archive/` paths point to missing folders
- vector search finds canonical docs before redirects or stale planning context

## Related Documents

- [Documentation Playbook](../playbooks/documentation.md)
- [Documentation Standard](../standards/documentation-standard.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)
