---
id: GUIDE-CLAUDE
title: "[GUIDE] Claude Code Operating Notes"
type: GUIDE
status: Approved
owner: FlockFlow
priority: Medium
tags:
  - documentation
  - governance
  - claude-code
depends_on:
  - $root/AGENTS.md
related:
  - $root/repository.manifest.yaml
  - $root/README.md
last_updated: 2026-07-09
---

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Start here

This repo is a documentation/knowledge-base, not source code — there are no build/lint/test commands.
Read [AGENTS.md](AGENTS.md) first; it is the operating contract for navigating and editing this repo (context loading order, manifest resolution, documentation standards, acceptance playbook) and takes precedence over anything below.
Then [README.md](README.md) for the human-readable directory map and current project status.

## Key entrypoints

- [Repository Manifest](repository.manifest.yaml) (repository root) — machine-readable registry of every knowledge area.
- [Process Manifest](manifests/process.manifest.yaml) — resolves a work request (develop/fix/discover/document/verify + target) to a process and its state file.
- [Stage Manifest](manifests/stage.manifest.yaml) — stage registry (planning → design → implementation → verification → acceptance, plus debugging/documentation/knowledge_maintenance), each stage pointing to a `stages/*.stage.yaml` with steps/gates/required evidence.
- [Execution Role Manifest](manifests/execution-role.manifest.yaml) — maps agent roles to `competencies/*.md`.

Only [Repository Manifest](repository.manifest.yaml) stays at the repository root among the manifests; the other three live under [Manifests](manifests/README.md) and [Competencies](competencies/README.md) respectively — this `@ai-orchestration` is a self-contained, portable instruction set, while [Repository Manifest](repository.manifest.yaml), [AGENTS](AGENTS.md), [CLAUDE](CLAUDE.md), and [PLANS](PLANS.md) are the thin root-level bootstrap. Don't create top-level `templates/`, `knowledge-map/`, `stages/`, or `workflows/` folders — those live under `@ai-orchestration`. Use source aliases (`@backend`, `@frontend`, `@product-knowledge`) instead of local filesystem paths in documentation; see [Source Code Context](product-knowledge/references/source-code-context.md).
