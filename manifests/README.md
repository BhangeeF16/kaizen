---
id: GUIDE-MANIFESTS-README
title: "[GUIDE] Manifests Index"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - manifests
depends_on:
  - $root/repository.manifest.yaml
related:
  - $root/ai-orchestration/README.md
last_updated: 2026-07-09
---

# Manifests

This directory holds the machine-readable orchestration manifests. `repository.manifest.yaml` (the location registry) stays at the repository root; these three resolve process/stage/role execution and are not Markdown Knowledge Objects, so they carry no YAML front-matter envelope themselves.

## Index

| Manifest                                                     | Purpose                                                                                                                               | Status   |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| [process.manifest.yaml](process.manifest.yaml)               | Resolves a work request (develop/fix/discover/document/verify + target) to a process definition and its state-file schema             | Approved |
| [stage.manifest.yaml](stage.manifest.yaml)                   | Registry of stages (planning through knowledge_maintenance), each pointing to its `ai-orchestration/stages/*.stage.yaml` and playbook | Approved |
| [execution-role.manifest.yaml](execution-role.manifest.yaml) | Maps agent execution roles to competencies, owned outputs, stop conditions, and required evidence                                     | Approved |

## Usage Rule

Load `process.manifest.yaml` first to resolve the target and process, then `stage.manifest.yaml` for the stage registry, then `execution-role.manifest.yaml` once a stage step names a role. See [AGENTS.md](../../AGENTS.md)'s Startup Algorithm for the full load order.
