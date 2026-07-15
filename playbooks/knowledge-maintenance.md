---
id: GUIDE-PLAYBOOK-KNOWLEDGE-MAINTENANCE
title: "[GUIDE] Knowledge Maintenance Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - knowledge-maintenance
  - retrieval
depends_on:
  - $root/ai-orchestration/stages/knowledge-maintenance.stage.yaml
related:
  - $root/repository.manifest.yaml
  - $root/ai-orchestration/README.md
  - $root/vector/README.md
last_updated: 2026-07-03
---

# Knowledge Maintenance Playbook

## Purpose

Use this playbook when the current stage is `knowledge_maintenance`.

## The What

Knowledge maintenance repairs drift in structure, metadata, links, manifests, retrieval indexes, canonical ownership, and stale generated context.

## The Where

Maintenance changes can touch repository-level maps, manifests, guides, standards, feature indexes, capability indexes, and generated vector artifacts.

## The Who

Primary role: Documentation Steward. Supporting roles: Team Lead, DevOps Engineer, Solution Architect, Business Analyst when domain ownership is unclear.

## The How

Load `knowledge-maintenance.stage.yaml`, scan first, classify findings, update canonical owners, validate paths, and refresh generated indexes.

## Inputs

- Drift report or user observation.
- Repository manifest.
- Stage manifest.
- Knowledge map.
- Vector index rules.

## Outputs

- Repaired links, metadata, manifests, and indexes.
- Updated knowledge maps.
- Validation evidence.
- Stage-state update.

## Todo List

- Run drift scans before editing.
- Classify each finding by canonical owner.
- Fix owner paths and links.
- Update manifests when entrypoints change.
- Refresh vector indexes after meaningful changes.

## Not Todo List

- Do not rewrite product knowledge without owner review.
- Do not add a new taxonomy type without updating the standard.
- Do not preserve obsolete paths for nostalgia.
- Do not treat generated indexes as canonical source.

## Evidence Required

- Metadata validation passes.
- Manifest path validation passes.
- Broken-link scan passes.
- Old-path scan passes for the targeted drift.
- Retrieval smoke can find the intended canonical entrypoints.

## Stop Conditions

- Canonical ownership cannot be determined.
- A deleted or moved path still has unresolved active references.
- The taxonomy does not support the proposed document type.
- User input is required to decide whether content is historical or canonical.

## Related Stage

- [Knowledge Maintenance Stage](../stages/knowledge-maintenance.stage.yaml)

## Related Documents

- [Repository Manifest](../../repository.manifest.yaml)
- [Knowledge Map](../README.md)
- [Vector Index](../../vector/README.md)
