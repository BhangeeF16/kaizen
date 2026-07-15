---
id: GUIDE-PROCESS-DEFINITIONS
title: "[GUIDE] Process Definitions"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - governance
  - automation
  - process
depends_on:
  - $root/ai-orchestration/manifests/process.manifest.yaml
  - $root/ai-orchestration/manifests/stage.manifest.yaml
  - $root/ai-orchestration/manifests/execution-role.manifest.yaml
related:
  - $root/AGENTS.md
  - $root/ai-orchestration/stages/README.md
last_updated: 2026-07-14
---

# Process Definitions

This folder contains machine-readable process definitions used by [Process manifest](../manifests/process.manifest.yaml).

Processes orchestrate stages over targets. They do not redefine stage steps, execution roles, or competencies.

## Index

| Process          | File                                              | Applies To                       | Purpose                                                                                                                                                                                                      |
| ---------------- | ------------------------------------------------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Development      | [Development](development.process.yaml)           | feature                          | Run the feature SDLC from planning through knowledge maintenance.                                                                                                                                            |
| Bug Fix          | [Bug Fix](bug-fix.process.yaml)                   | bug, feature                     | Reproduce, fix, verify, accept, and document defects.                                                                                                                                                        |
| Discovery        | [Discovery](discovery.process.yaml)               | feature, documentation area      | Gather requirements and design without implementation.                                                                                                                                                       |
| Documentation    | [Documentation](documentation.process.yaml)       | feature, documentation area      | Canonicalize docs, manifests, links, state, and vector context.                                                                                                                                              |
| Verification     | [Verification](verification.process.yaml)         | feature, bug, documentation area | Prove existing work without adding new scope.                                                                                                                                                                |
| Knowledge Update | [Knowledge Update](knowledge-update.process.yaml) | feature, documentation area      | Business Analyst structures and promotes a requirement (draft); Solution Architect clears its own questions and finalizes it into product-knowledge — no feature slice, technical design, or implementation. |

## Rules

- Load [Process manifest](../manifests/process.manifest.yaml) before loading a process definition.
- Use process definitions to choose stages.
- Use stage definitions to execute steps.
- Use execution roles to resolve competencies.
- Store process state with the target being processed.
- Stop for approval before scope expansion beyond the target's original request.
