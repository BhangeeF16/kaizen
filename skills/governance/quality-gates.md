---
id: GUIDE-QUALITY-GATES
title: "[GUIDE] Documentation Quality Gates"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - quality
depends_on:
  - $root/README.md
related:
  - $root/README.md
last_updated: 2026-07-16
---

# Documentation Quality Gates

A documentation change is acceptable only when active links point to active paths, every Markdown file has valid YAML front matter, manifests point to real paths, canonical owners are not duplicated, and related canonical owners were reviewed for status drift.

After broad changes, run these audits, plus the [Acceptance Playbook](../skills/acceptance/playbook.md):

- **Structure audit**: every active top-level folder is registered in `repository.manifest.yaml`; no orphaned or undocumented folders exist.
- **Metadata audit**: every active Markdown file has complete, valid YAML front matter with an allowed `type` and `status`.
- **Active old-path search**: grep the full tree for any path that was moved, renamed, or deleted in the change; confirm zero remaining hits outside historical logs such as `CHANGELOG.md`.
- **Manifest path validation**: every path referenced inside `repository.manifest.yaml`, `ai-orchestration/manifests/process.manifest.yaml`, and `ai-orchestration/manifests/stage.manifest.yaml` resolves to a real file.
- **Vector refresh**: refresh the generated local search index after meaningful documentation changes, or explicitly record that it was not run.

Reference catalog changes must also prove that active `references/` folders are intentional. The current active model is HTTP API plus integrations only. Do not recreate active command, query, testing, or placeholder event reference folders without an approved plan and a real consumer.

Generated placeholder text from seeded reference folders and seeded templates is not acceptable in active source documentation.

## Delivery Gates

For implementation or architecture documentation, record the exact evidence that supports the status claim. Do not mark work complete because the plan was edited.

Minimum gates:

- build or documentation validation command identified
- unit/integration/smoke evidence recorded when behavior is claimed
- Docker/Testcontainers availability recorded before claiming integration tests passed
- vector indexes refreshed after meaningful docs/source changes
- assumptions, edge cases, and residual risks captured
- required Mermaid sequence diagrams included for cross-capability, messaging, orchestration, auth, external-provider, or multi-state flows, or an explicit reason recorded for using prose instead

## Canonical Ownership Gates

Before moving or deleting documentation:

- identify the canonical owner
- confirm unique content exists in the owner or move it there first
- update incoming links
- preserve durable rationale in `decisions/`, the relevant implementation plan retrospective, or the current canonical owner
- keep quick-load summaries as indexes only, never as canonical owners
- record deletion rationale when a superseded document is removed

## Retrieval Gates

After broad knowledge-base changes, run vector searches that prove canonical owners are discoverable. Stale planning context may appear, but it must not be the only or primary source for current truth.

## Evidence Gates

When an implementation plan is marked `Completed`, its evidence section must include the validation commands or scans that support the status claim. Summary documents should link to that evidence instead of copying volatile output.

If a document is deleted, the implementation plan must record why deletion was safe and where its unique knowledge now lives.

## Stage State Gates

A process transition is not complete unless the target README's `## Status` block is updated in the same change set as the related documents or evidence.

Where the conductor (`tooling/orchestrate/`) is installed, every condition listed below is mechanically refused by `orchestrate transition` rather than something to check by hand — see [Delivery Governance](../skills/delivery-governance/delivery-governance.md). In a conductor-less environment, verify each by hand.

A stage transition is invalid when:

- the current stage or step does not exist
- the next stage or step does not exist
- the role does not exist in `execution-role.manifest.yaml`
- required evidence is missing
- `blocking_questions` is not empty
- `on_blocked` or `on_material_unknown` has fired and no answer is recorded
- security-sensitive work lacks security evidence
- a document promoted by `promote_to_product_knowledge` is reported complete while still at lifecycle status `Requirements` (draft) — it must reach `Approved` via `finalize_promoted_knowledge` first

## Stop Conditions

Stop and do not accept the change if:

- manifest paths do not resolve
- a changed active Markdown file lacks YAML front matter
- a topic has two conflicting canonical owners
- related canonical owners still show a previous status after the change
- exact implementation or documentation evidence is missing from the completed implementation plan
- business rules contain engineering-only constraints
- active documents point to missing `archive/` documentation paths
- a change recreates a documentation `archive/` directory without an approved plan
- quick-load files direct agents to removed or stale summary documents as current truth
- a design with async messaging, orchestration, authorization evaluation, external provider delivery, or multi-service state changes lacks both a Mermaid sequence diagram and a written exception
- a state record was edited outside `orchestrate transition` (detected by `orchestrate state check`)
- a stage blocker or material unknown is unresolved
