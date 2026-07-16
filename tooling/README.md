---
id: GUIDE-TOOLING-README
title: "[GUIDE] Tooling — Orchestrate Conductor"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - tooling
  - automation
depends_on:
  - ../AGENTS.md
related:
  - ../scripts/README.md
last_updated: 2026-07-16
---

# Tooling — Orchestrate Conductor

This folder holds `orchestrate`, a small deterministic Python program (the "conductor") that executes the process/stage rulebook defined elsewhere in this repository — `manifests/`, `processes/`, `stages/`, `competencies/` — as code, instead of leaving an agent to interpret that YAML as prose. Before this tool existed, an AI agent working a stage had to read the rulebook and decide for itself what step it was on, judge its own gate, pick its own transition, and hand-edit two state records (a `## Status` block in the target's `README.md`, and an optional `process-state.yaml` file) — a process that is probabilistic, token-expensive, and prone to letting the two state records quietly disagree. The conductor removes the interpretation step: it validates the rulebook itself, owns both state records as a single atomic write, and can run one step of work through a Claude Code session and evaluate the result by rule rather than by trusting a self-report.

The conductor is portable: because it lives inside this repository rather than a separate tools repo, copying `ai-orchestration/` into a new project carries the rulebook and its referee together. This is distinct from [Scripts](../scripts/README.md), which holds the PowerShell doc-maintenance and vector-search tooling — orthogonal, file-oriented utilities rather than a rulebook executor.

## Install

From `ai-orchestration/tooling/orchestrate/`:

```powershell
    python -m venv .venv
    .venv\Scripts\python -m pip install -e ".[dev]"
```

This installs the `orchestrate` console script into the venv plus `pytest` for the test suite. The optional Claude Agent SDK adapter needs one more package:

```powershell
    .venv\Scripts\python -m pip install -e ".[sdk]"
```

The venv is disposable — if Python or the venv breaks, delete `.venv` and re-run the two setup commands; nothing of lasting value lives in it. All durable state is: tracked files in this git repository, the append-only journal, and scratch run directories under `.agent/runs/`.

## Commands

Run everything through the venv's `orchestrate` executable (or `python -m orchestrate` if the console script isn't on `PATH`). All commands accept `--root <path>` to point at a specific `ai-orchestration` checkout; when omitted, the conductor walks up from its own installed location until it finds `repository.manifest.yaml`.

- **`orchestrate lint [--json]`** — validates every process/stage/role YAML file against its JSON Schema and twelve cross-reference rules (does every referenced stage, step, role, competency, and path actually exist; are transition keys complete and only from the declared vocabulary; are gate scores sane; are there duplicate ids). Prints one line per finding and a summary count. **Exit codes:** `0` clean (warnings allowed), `1` one or more errors.
- **`orchestrate state show --target <path> [--json]`** — reads a target directory's `README.md` `## Status` block and, when present, its `process-state.yaml`, and prints both plus any drift between them. Read-only. **Exit:** always `0`.
- **`orchestrate state check --target <path> [--json]`** — the same read, but exits with a code a script can branch on: `0` clean (or no `process-state.yaml` and no drift possible), `2` the two records disagree (drift is named field-by-field), `3` the target has no `process-state.yaml` (uninitialized — the README block may or may not exist).
- **`orchestrate init --target <path> --process <id> --type <type> --id <label> [--root <path>]`** — creates `process-state.yaml` for a target. Refuses if one already exists. When the target's `README.md` already has a `## Status` block, adopts its current stage/step/role/result; otherwise starts at the process's declared entry point with result `not_started` and writes a fresh `## Status` block. **Exit:** `0` success, `1` refused (already initialized, or unknown process id).
- **`orchestrate transition --target <path> --result <key> [--evidence <text> ...] [--note <text>] [--score <n>] [--question <text>] [--answers <text>] [--json]`** — the only sanctioned way to move a target's state forward. `--result` must be one of the ten declared transition keys (`on_pass`, `on_pass_with_risks`, `on_score_below_minimum`, `on_failure`, `on_blocked`, `on_material_unknown`, `on_missing_evidence`, `on_security_gap`, `on_docs_drift`, `on_manual_approval_required`). Advancing keys (`on_pass`, `on_pass_with_risks`) refuse without at least one `--evidence` argument, and refuse while `blocking_questions` is non-empty unless `--answers` is supplied (which also clears the list and is recorded as the target's status note). Re-applying the exact same transition from the exact same current step is a no-op, not an error. Both state records are written atomically together — after a legal transition, `state check` always reports clean. **Exit:** `0` accepted or no-op, `1` refused.
- **`orchestrate run-step --target <path> [--adapter claude-cli|claude-sdk] [--dry-run] [--commit] [--max-turns N] [--timeout S] [--json]`** — assembles a "mission envelope" for the target's current step (the executing role's identity and competencies, the step's contract, the stage's playbook injected as a judgment appendix, and the answer-sheet schema the node must satisfy), runs it through one headless Claude Code session, validates the returned `result.json` against the answer-sheet schema, and evaluates the gate deterministically. `--dry-run` prints the assembled envelope and exits without spawning anything — always run this first to sanity-check a new step or rulebook edit. The default run creates a timestamped scratch directory under `<workspace>/.agent/runs/`, saves the envelope, the raw adapter transcript, and the validated result, appends a `run_step` journal line, and prints the verdict plus the exact `orchestrate transition` command that would commit it — without running that command. `--commit` runs it immediately in the same invocation. **Exit:** `0` ran to a verdict (even a `on_blocked`/`on_missing_evidence` verdict is a successful run, since the point is a deterministic evaluation, not a guaranteed pass), `1` the adapter itself failed (subprocess/timeout/schema-invalid answer sheet) or an unknown adapter was named, `3` the target has no `process-state.yaml` yet.

## The journal

Every accepted `transition`, every `init`, and every `run_step` appends one JSON line to an append-only journal, by default at `<workspace>/.agent/runs/journal.jsonl` — `<workspace>` is found by walking up from the conductor's installed location until a directory containing `.agent/` is found (on this machine, that resolves to `D:\FlockFlow\.agent\runs\journal.jsonl`); with no such ancestor, it falls back to `~/.orchestrate/runs/journal.jsonl`. The journal is machine-local scratch, not tracked knowledge — duplicate or replayed lines are harmless history, never a correctness problem.

## Resuming after an interruption

Nothing here needs to be "resumed" in the sense of restoring in-memory state: all durable state is the target's own two files plus the journal, both ordinary filesystem content. If a `run-step` is interrupted mid-flight, its scratch run directory under `.agent/runs/` is safe to delete; no target state changes unless `--commit` completed or its printed transition command was actually run. If you're unsure what state a target is in, `orchestrate state show --target <path>` always tells you the truth without side effects. See [Exec Plans Standard](../standards/exec-plans-standard.md) for how this tool itself was designed and built — the ExecPlan that specified it is the fullest account of its design rationale.

## Scope: Phases 0–2

This tool currently implements three of a larger design's phases: Phase 0 (`lint`), Phase 1 (`state`/`init`/`transition`), and Phase 2 (`run-step`, one step at a time, always requiring a human to commit the result or pass `--commit`). A fourth phase — looping `run-step` automatically across an entire process until an interrupt or a required approval — is deliberately out of scope here; each phase is meant to earn trust before the next is built on top of it.
