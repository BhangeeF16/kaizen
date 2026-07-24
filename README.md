---
id: GUIDE-README
title: "[GUIDE] Kaizen Plugin Index & Orchestration Manual"
type: GUIDE
status: Approved
owner: FlockFlow
priority: Medium
tags:
  - documentation
  - governance
depends_on:
  - AGENTS.md
related:
  - repository.manifest.yaml
  - CHANGELOG.md
last_updated: 2026-07-24
---

# Kaizen Plugin Index & Orchestration Manual

This repository is `kaizen`, a self-contained Claude Code plugin: the intelligence layer that governs how a software factory (Claude Code itself) plans, designs, implements, reviews, verifies, accepts, and learns. Its commands, skills, and personas describe generic SDLC roles and procedures, not any one product's business logic — it is installed as a plugin, standalone, and does not assume a sibling directory or a specific host workspace layout. [AGENTS](AGENTS.md) states the operating rules; this file is the map.

> This plugin is installed independently of any specific product's workspace. Treat this document as complete and sufficient on its own.

## 1. Directory Index

- [commands/](commands/) — the three process orchestrators and their flat process definitions: `develop.md`/`develop.process.yaml`, `fix-bug.md`/`fix-bug.process.yaml`, `discover.md`/`discover.process.yaml`.
- [agents/](agents/) — the 13 persona files: 11 dispatchable worker personas (business-analyst, solution-architect, ui-ux-developer, backend-developer, frontend-developer, db-administrator, code-reviewer, security-reviewer, qa-engineer, devops-ops, documentation-steward), the propose-only `debrief`, and `delivery-lead` — worn by the orchestrating session itself, never dispatched. Each persona carries its own domain lens: questions to challenge, review rules, stop conditions, required evidence.
- [skills/](skills/) — two kinds of content:
  - **Action skills** (one directory per worker verb, e.g. `gather-requirements/`, `implement-slice/`, `reproduce-failure/`) — each defines one dispatchable unit of work: its rules, result contract, and (for merged verbs) an `arguments:`-parameterized body where the action id (and, for `write-document`, a doctype/mode pair) selects the contract. Five are merged verbs serving multiple actions: `implement-slice` (backend/frontend implementation, minimal fixes), `review-diff` (correctness and security-pattern passes), `review-evidence` (the four verification judgments), `record-evidence` (the three durable-recording actions), `write-document` (drafting an ADR, filing a promoted requirement row, updating docs after a slice).
  - **Meta-skills** — `evidence-verification` (the delivery-lead's in-session checkpoint procedure — reads routing directly off the currently-injected process definition, carries no copy of its own), `delivery-governance` (the state contract), `parallel-tracks` (worktree-parallel dispatch), `reasoning`, `governance`, `agent-conduct`, `documentation-standards`, `exec-plans-standard`, `init-workspace`.
- [templates/](templates/README.md) — the 17 approved-doctype skeletons `write-document` fills (ADR, feature, business rule, capability, user flow, and so on).
- [hooks/](hooks/hooks.json) — mechanical guardrails: knowledge-search steering, push authorization, worktree checkout guard, documentation quality gates, session-start nudge.
- [bin/](bin/README.md) — bundled executables: vector index build/search, reference finding, bulk content removal, the hook scripts, and `check-develop-run.py` (mechanical run-journal verification).
- [scripts/](scripts/README.md) — legacy PowerShell originals of the `bin/` ports, kept pending final triage.
- [CHANGELOG](CHANGELOG.md) — the history of every significant change to this rulebook.

## 2. The Three Commands

| Command | What it runs | Ends with |
| --- | --- | --- |
| `/develop` | One feature target through the full SDLC: planning → design → implementation (parallel tracks when independent) → code review → verification → acceptance → knowledge maintenance | Recorded outcome, then a process retrospective |
| `/fix-bug` | One defect: reproduce → isolate (in-session, demonstrated cause only) → minimal fix → verify → review → accept → knowledge maintenance | Recorded outcome, then a process retrospective |
| `/discover` | Requirements, and optionally design, with no implementation | Recorded findings and a `/develop` continuation offer |

Every run: one in-session delivery-lead orchestrator, per-action dispatches to named personas, in-session evidence verification at checkpoints, a live-appended run journal under the workspace `.agent/runs/`, human-in-the-loop at mandatory holds and material ambiguity.

## 3. Retrieval and Search Strategy

Start with [AGENTS](AGENTS.md), [Repository Manifest](repository.manifest.yaml), and this README, then load the canonical owner for the topic. The generated local search index lives outside this repository (workspace `.agent/.vector/`); build and query it with `bin/update-vector-db.py` / `bin/search-vector-db.py` — see [bin/README](bin/README.md) for flags. Use search only after loading canonical handwritten context.

## 4. Lifecycle Statuses

Allowed statuses for Markdown Knowledge Objects: Idea, Discovery, Requirements, Design, Approved, Implementation, Completed, Deprecated, Archived — enforced mechanically by the documentation quality-gates hook. Delivery-run state is a separate thing, governed by the `delivery-governance` skill's state contract.

## 5. Where Old Concepts Went

For anyone returning after the 2026-07 restructuring: processes became command process definitions (`commands/*.process.yaml`); stage step lists became action skills; competencies were folded into the persona files; the team-lead role became the fused `delivery-lead` orchestrator persona; Blind Re-Score became the `evidence-verification` checkpoint practice; the conductor (`tooling/orchestrate/`) and its manifests were retired in favor of the flattened commands and the run journal. The `stage.yaml` rulebook files (one short-lived layer of indirection: contract data shared across up to 8 old per-stage commands) were retired last — their `required_inputs`/`required_outputs`/`security_checks`/routing content now lives directly on each action's and checkpoint's own entry in the three `process.yaml` files, the one file already live-injected every run; `adr-drafting` collapsed entirely into `write-document` plus ordinary checkpoint handling; `process-retrospective` was renamed `debrief` (the `process_retrospective` action id is unchanged). [CHANGELOG](CHANGELOG.md) records each step of that history.
