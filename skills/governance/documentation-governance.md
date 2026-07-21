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
  - $root/README.md
related:
  - $root/README.md
last_updated: 2026-07-16
---

# Documentation Governance

## Purpose

This guide defines how this documentation stays trustworthy as the system changes. Every Markdown file in `$root/` is a Knowledge Object with one owner, one type, one lifecycle status, and a clear maintenance responsibility.

## Canonical Ownership

[Repository Manifest](../../repository.manifest.yaml) is the sole canonical registry of which folder owns which knowledge area. Do not restate that list here; if it drifts from this document's "Ownership Boundaries" table below, `repository.manifest.yaml` wins for location and this table wins for Owns/Must Not Own semantics.

## Lifecycle Rules

Use these statuses consistently: `Idea`, `Discovery`, `Requirements`, `Design`, `Approved`, `Implementation`, `Completed`, `Deprecated`, `Superseded`, and `Archived`. Use `Superseded` specifically for decision records (ADRs) that a later decision has replaced; the record stays in place for historical context, but is no longer in force. Use `Deprecated` for other document types being phased out without a specific successor.

Do not mark a document `Completed` unless its acceptance evidence exists. Do not mark a document `Archived` unless active navigation no longer depends on it.

## Status Synchronization

Before marking implementation or documentation work `Completed`, update every directly related canonical owner. At minimum, check the feature README or implementation plan, readiness summaries, relevant capability docs, relevant architecture or decision docs, references, maps, manifests, and quick-load entrypoints touched by the change.

Do not copy full evidence into every summary document. Summary documents should state the current status, date, and link to the completed implementation plan evidence.

## State Records

The target README's `## Status` block must be updated with the same change set as the documents or implementation evidence that caused the transition. Review related canonical owners before marking a stage step complete.

Where the conductor (`tooling/orchestrate/`) is installed and initialized against a target, `process-state.yaml` is the authoritative state record and the README `## Status` block is a generated projection rendered from it — see [Delivery Governance](../skills/delivery-governance/delivery-governance.md). Neither record is hand-edited in that case; both are written together, atomically, by `orchestrate transition`, so the two records cannot disagree. An out-of-band edit to either file is a documentation defect, caught by `orchestrate state check`, not a "stale state" condition to route through the documentation stage.

## Diagram Governance

Mermaid sequence diagram rules are owned by [Documentation Standard](../skills/documentation-standards/documentation-standard.md#mermaid-sequence-diagram-rules). Feature and architecture docs that involve cross-capability workflows, messaging, orchestration, authorization evaluation, external providers, or multi-service state changes must include the required sequence diagram or record why prose is clearer.

## Ownership Boundaries

This repository (`ai-orchestration/`) owns standards, governance, playbooks, and review procedures. It does not own product facts or bounded-context business rules.

## Knowledge Layers And Reference Direction

This knowledge base is composed from separate repositories orchestrated together, each self-describing its own scope in its own README and AGENTS/CLAUDE files. This repository is the instructions layer — portable, containing no product facts, brand name, or tech-stack specifics. Do not restate another repository's contents or structure here; read that repository's own README/AGENTS instead.

Reference direction:

- This repository's own definitional content — its procedures, required outputs, or rules — must not depend on an external document to complete its meaning; that content must be self-contained here. A document whose job is context-loading order or navigation (for example, `README.md`) may still link out to another repository's index as a loading target for the broader task — that is instructing the agent where to go next, not this repository depending on that content for its own definition.

Update timing:

- This repository updates when the operating process or governance itself changes, independent of any single feature.

## Business Rule And Engineering Rule Split

Documentation rules live in this repository's [Documentation Standard](../skills/documentation-standards/documentation-standard.md). Delivery or test acceptance rules live in this repository's [Documentation Quality Gates](quality-gates.md).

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

Historical rationale that must remain discoverable belongs in another repository's decision records, the relevant implementation plan retrospective, or the current canonical owner. Active docs must not point to missing `archive/` paths.

Product-domain statuses such as "Archived vendor" or "Archived employee" are allowed when they describe business state. Do not remove domain status language while cleaning documentation archive paths.

## Vector Refresh Policy

Refresh vector indexes after meaningful documentation or source changes. Generated vector files are not hand-edited.

Exact validation evidence belongs in the completed implementation plan's `Outcomes & Retrospective` or evidence section. Readiness summaries may link to that evidence, but must not duplicate volatile command output or test counts unless the document is explicitly a dated snapshot.

## Portable Path Policy

Documentation must be portable across workstations. Use Markdown links for prose references to documentation, reference-style links for repeated documentation references, and anchors for stable sections. Plain paths are allowed only in command examples, validation scans, source-code entrypoint lists, or alias documentation. Do not write Windows drive-root paths, user-profile paths, or Unix home paths anywhere under `$root/`, including generated vector indexes. Historical references should use repository-relative paths or symbolic labels such as "external reference checkout".

## Acceptance Playbook

Before accepting documentation work, record:

- assumptions made
- missing dependencies
- edge cases and failure modes
- alternative designs considered
- validation commands and results
- residual risks and open questions

Use [Acceptance Playbook](../skills/acceptance/playbook.md) for the full audit shape.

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

- [Documentation Playbook](../skills/documentation/playbook.md)
- [Documentation Standard](../skills/documentation-standards/documentation-standard.md)
