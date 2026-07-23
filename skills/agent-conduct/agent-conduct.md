---
id: GUIDE-AGENT-CONDUCT
title: "[GUIDE] Agent Conduct"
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
  - ai-contributor-guide.md
  - ../AGENTS.md
last_updated: 2026-07-16
---

# Agent Conduct

This document describes behavioral rules for an AI agent working in this repository. These rules describe underlying behavior, not specific tool names, because agent environments differ. Apply the intent of each rule using whatever equivalent mechanism your environment provides.

## Ask Questions

Ask a clarifying question through your environment's clarification mechanism when you are blocked on a material decision that cannot be resolved safely from local context. If a required output document is expected, record the question and its answer in that output document rather than only in conversation.

## Sub-agents Instance Per Role

When the conductor (`tooling/orchestrate/`) runs a step via `orchestrate run-step`, this is a mechanical fact rather than a guideline to follow: every node is a fresh, isolated Agent session containing only its assembled mission envelope (role identity, competencies, step contract) — there is no shared context between steps to leak.

In an interactive session without the conductor, apply the same discipline by hand: whenever a different execution role (see [Execution Role Manifest](../../manifests/execution-role.manifest.yaml)) is assigned, instantiate a new, isolated sub-agent for that role or step rather than continuing in the same context, and track its progress via tasks in the active implementation plan.

- **Context Isolation:** Sub-agents operate with distinct context windows; spinning up a fresh agent per step prevents state leak and execution errors.
- **Strict Permissioning:** Enforcing role-based boundaries guarantees that an agent only has the exact permissions mandated by the active step's execution role.

## Use Scripts Where You Can

For repetitive, deterministic, or automatable work, prefer creating or updating a reusable script under this repository's own `scripts/` folder (see [Scripts](../../scripts/README.md)) instead of repeating manual reasoning. Scripts may be written in any language suited to the task (shell, PowerShell, Python, etc.). Examples include but are not limited to: link validation, markdown linting, dead-link detection, and index generation. Always execute the script instead of repeating manual reasoning.

## Lazy File Reading

For files longer than approximately 150 lines, read only the relevant range rather than the entire file, when your environment's file-reading tool supports ranged or offset reads.

## Narrow Grep Search

Scope searches with specific file-type or path filters rather than searching the entire repository broadly.

## Precision Code Edits

Prefer targeted, minimal-diff edits over full-file rewrites when your environment supports them.

## Terse CLI Commands

Limit terminal output verbosity (errors-only builds, limited log or history output) to avoid flooding context.

## Durable State Pointers

Where the conductor is installed, state records are conductor-written (the README `## Status` block and `process-state.yaml`, kept in agreement by `orchestrate transition`) and every transition is recorded in the journal — do not re-paste either record's content in conversational output; point to the target path or the journal instead. The same rule applies more generally: do not re-summarize or re-paste large plans or content in conversational output; point to the generated artifact or file instead.
