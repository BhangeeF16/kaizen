---
id: GUIDE-PLAYBOOK-DOCUMENTATION
title: "[GUIDE] Documentation Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - canonicalization
  - markdown
depends_on:
  - $root/skills/documentation/stage.yaml
related:
  - $root/skills/documentation-standards/documentation-standard.md
  - $root/skills/_shared/competencies/documentation.md
last_updated: 2026-07-16
---

# Documentation Playbook

## Purpose

Use this playbook when the current stage is `documentation`.

## The What

Documentation updates canonical knowledge objects, links, metadata, manifests, and generated indexes after product or architecture changes.

## The Where

Use the canonical owner rules in [Documentation Standard](../skills/documentation-standards/documentation-standard.md). Do not duplicate the same fact across memory, architecture, and capability docs.

## The How

Load `documentation.stage.yaml`, update canonical owners first, repair links, update manifests when paths change, then refresh vector indexes.

## Inputs

- Completed implementation or design change.
- Canonical ownership map.
- Documentation standard.

## Outputs

- Updated knowledge objects.
- Valid links and metadata.
- Updated manifests.
- Refreshed vector indexes when meaningful.

## Not Todo List

- Do not add plain local machine paths.
- Do not create shallow duplicate docs.
- Do not leave stale status or evidence.
- Do not finalize until related canonical owners have been reviewed.

## Related Stage

- [Documentation Stage](../skills/documentation/stage.yaml)

## Related Documents

- [Documentation Standard](../skills/documentation-standards/documentation-standard.md)
- [Documentation Competency](../skills/_shared/competencies/documentation.md)
- [Repository Manifest](../../repository.manifest.yaml)
