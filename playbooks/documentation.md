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
  - $root/ai-orchestration/stages/documentation.stage.yaml
related:
  - $root/ai-orchestration/standards/documentation-standard.md
  - $root/ai-orchestration/competencies/documentation.md
last_updated: 2026-07-06
---

# Documentation Playbook

## Purpose

Use this playbook when the current stage is `documentation`.

## The What

Documentation updates canonical knowledge objects, links, metadata, manifests, stage state, and generated indexes after product or architecture changes.

## The Where

Use the canonical owner rules in [Documentation Standard](../standards/documentation-standard.md). Do not duplicate the same fact across memory, architecture, and capability docs.

## The Who

Primary role: Documentation Steward. Supporting roles: Team Lead, Business Analyst, Solution Architect, QA Engineer.

## The How

Load `documentation.stage.yaml`, update canonical owners first, repair links, update manifests when paths change, then refresh vector indexes.

## Inputs

- Completed implementation or design change.
- Canonical ownership map.
- Documentation standard.
- Current stage state.

## Outputs

- Updated knowledge objects.
- Valid links and metadata.
- Updated manifests.
- Updated stage state.
- Refreshed vector indexes when meaningful.

## Todo List

- Find the canonical owner before editing.
- Use Markdown links for prose references.
- Use aliases only as documented source-code context.
- Update related owners, not just the directly edited file.
- Run metadata, link, path, manifest, and vector checks.

## Not Todo List

- Do not add plain local machine paths.
- Do not create shallow duplicate docs.
- Do not leave stale status or evidence.
- Do not finalize until related canonical owners have been reviewed.

## Evidence Required

- Metadata validation passes.
- Broken-link scan passes.
- Local/stale path scan passes.
- Manifest paths resolve.
- Vector indexes are refreshed when content changes materially.

## Stop Conditions

- Canonical owner is unclear.
- A doc move would break unresolved references.
- Related owner review reveals status drift.
- Validation scans fail.

## Related Stage

- [Documentation Stage](../stages/documentation.stage.yaml)

## Related Documents

- [Documentation Standard](../standards/documentation-standard.md)
- [Documentation Competency](../competencies/documentation.md)
- [Repository Manifest](../../repository.manifest.yaml)
