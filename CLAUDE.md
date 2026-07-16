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
  - AGENTS.md
related:
  - repository.manifest.yaml
  - README.md
last_updated: 2026-07-16
---

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> This repository may be one component composed by an external orchestrator on the maintainer's machine. Treat this document as complete and sufficient on its own.

## Start here

This repo is a documentation/knowledge-base, not source code — there are no build/lint/test commands.
Read [AGENTS.md](AGENTS.md) first; it is the operating contract for navigating and editing this repo (context loading order, manifest resolution, documentation standards, acceptance playbook) and takes precedence over anything below.
Then [README.md](README.md) for the human-readable directory map and current project status.

## Key entrypoints

- [Repository Manifest](repository.manifest.yaml) (repository root) — machine-readable registry of every knowledge area.
- [Process Manifest](manifests/process.manifest.yaml) — resolves a work request (develop/fix/discover/document/verify + target) to a process and its state file.
- [Stage Manifest](manifests/stage.manifest.yaml) — stage registry (planning → design → implementation → verification → acceptance, plus debugging/documentation/knowledge_maintenance), each stage pointing to a `stages/*.stage.yaml` with steps/gates/required evidence.
- [Execution Role Manifest](manifests/execution-role.manifest.yaml) — maps agent roles to `competencies/*.md`.
- [Tooling](tooling/README.md) — the `orchestrate` conductor: `lint`, `state show/check`, `init`, `transition`, and `run-step` execute the rulebook above as code instead of leaving it to prose interpretation.

Only [Repository Manifest](repository.manifest.yaml) stays at the repository root among the manifests; the other three live under [Manifests](manifests/README.md) and [Competencies](competencies/README.md) respectively. This repository is a self-contained, portable AI-agent orchestration framework — processes, stages, competencies, governance, and standards live here. [Repository Manifest](repository.manifest.yaml) is the machine-readable registry of this repository's own structure. Don't create top-level `templates/`, `knowledge-map/`, `stages/`, or `workflows/` folders outside their designated locations within this repository.
