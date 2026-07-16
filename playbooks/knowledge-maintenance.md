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
  - $root/stages/knowledge-maintenance.stage.yaml
related:
  - $root/repository.manifest.yaml
  - $root/README.md
  - $root/vector/README.md
last_updated: 2026-07-16
---

# Knowledge Maintenance Playbook

## Purpose

Use this playbook when the current stage is `knowledge_maintenance`.

## The What

Knowledge maintenance repairs drift in structure, metadata, links, manifests, retrieval indexes, canonical ownership, and stale generated context.

## The Where

Maintenance changes can touch repository-level maps, manifests, guides, standards, feature indexes, capability indexes, and generated vector artifacts.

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

## Not Todo List

- Do not rewrite product knowledge without owner review.
- Do not add a new taxonomy type without updating the standard.
- Do not preserve obsolete paths for nostalgia.
- Do not treat generated indexes as canonical source.

## Related Stage

- [Knowledge Maintenance Stage](../stages/knowledge-maintenance.stage.yaml)

## Related Documents

- [Repository Manifest](../../repository.manifest.yaml)
- [Knowledge Map](../README.md)
- [Vector Index](../../vector/README.md)
