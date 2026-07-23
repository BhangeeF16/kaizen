---
id: GUIDE-AI-CONTRIBUTOR
title: "[GUIDE] AI Contributor Guide"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - governance
  - ai
depends_on:
  - README.md
related:
  - AGENTS.md
last_updated: 2026-07-16
---

# AI Contributor Guide

Load context in this order: [AGENTS](../../AGENTS.md), [README](../../README.md), [Repository Manifest](../../repository.manifest.yaml), [Process Manifest](../../manifests/process.manifest.yaml) when a process is requested, [Stage Manifest](../../manifests/stage.manifest.yaml), the active target's README `## Status` block (see [Delivery Governance](../delivery-governance/delivery-governance.md)), current process definition under [Process Definitions](../processes/README.md), current stage YAML under [Stage Definitions](../stages/README.md), [Guides](../../README.md), [Knowledge Map](../../README.md), [Context Map](../../README.md), relevant competency docs, then the relevant capability, feature, decision, business rule, and reference documents.

When a stage step names a role, load [Execution Role Manifest](../../manifests/execution-role.manifest.yaml) and the competencies listed for that role. [Role Profiles And Stage Sequencing](../../README.md) explains how to interpret role passes; it is not the machine-readable role registry. Execution roles are not product IAM roles or new canonical owners.

When stage automation is active, act only on the current stage step. If the step reaches a blocker or material unknown, ask the required user question and stop until answered.

When process automation is active, use [Process Manifest](../../manifests/process.manifest.yaml) and [Process Definitions](../processes/README.md) to resolve the target and selected process before loading stage details.

When adding or changing knowledge, search first, update the canonical owner, keep metadata valid, and add related links. If a document is superseded, move unique rationale into the canonical owner or the completed implementation plan retrospective, then delete the stale document when its incoming links are updated.

Before accepting work, perform the [Acceptance Playbook](../acceptance/playbook.md) and separate facts, inferences, and recommendations.

When creating or reviewing feature, architecture, integration, auth, messaging, or orchestration docs, apply the [Mermaid Sequence Diagram Rules](../documentation-standards/documentation-standard.md#mermaid-sequence-diagram-rules). If the design includes async messaging, orchestration, authorization evaluation, or external provider delivery, include a sequence diagram or record why prose is clearer.
