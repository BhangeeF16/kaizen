---
id: COMPETENCY-DOCUMENTATION
title: "[COMPETENCY] Documentation"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
depends_on:
  - $root/ai-orchestration/standards/documentation-standard.md
related:
  - $root/AGENTS.md
last_updated: 2026-07-03
---

# Documentation Competency

Use this competency for knowledge-base restructuring, canonical-source decisions, metadata, cross-references, manifests, vector refreshes, and acceptance audits.

## When To Load

Load this for:

- Any change under the requirement knowledge base.
- Documentation restructuring or canonical owner changes.
- Metadata/taxonomy/manifest/map updates.
- Documentation review or acceptance audit.
- Vector refresh and retrieval validation.

## Required Context

- [AGENTS](../../AGENTS.md)
- [Repository Manifest](../../repository.manifest.yaml)
- [Stage Manifest](../manifests/stage.manifest.yaml)
- [Knowledge Map](../README.md)
- [Context Map](../README.md)
- [Documentation Standard](../standards/documentation-standard.md)
- [Acceptance Playbook](../playbooks/acceptance.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)

## Source Paths To Inspect

- requirement knowledge-base root
- [guides](../README.md)
- [vector](../../vector/README.md)
- relevant backend source only when documentation claims implementation behavior.

## Questions To Challenge

- Is there already a canonical owner for this knowledge?
- Is this document preserving facts, or duplicating unstable implementation details?
- Does every Markdown file have valid front matter?
- Do manifests and maps point to active paths?
- Are missing `archive/` documentation path references removed while legitimate product-domain `Archived` statuses remain intact?
- Was vector search refreshed after meaningful changes?

## Common Failure Modes

- Moving docs without updating links, manifests, maps, and vector indexes.
- Metadata that is syntactically valid but semantically useless.
- Placeholder files that make the knowledge base look complete.
- Duplicating business rules in memory, feature docs, and capability docs.
- Claiming accuracy without source inspection or validation.

## Validation Evidence

- Placeholder scan.
- YAML front matter scan.
- Manifest path validation.
- Active old-path/reference scan.
- Vector index refresh and search smoke.
- Acceptance audit with assumptions, edge cases, validation strategy, and residual gaps.

## Related Stages

- `documentation`
- `knowledge_maintenance`
- `review`
- `acceptance_audit`
