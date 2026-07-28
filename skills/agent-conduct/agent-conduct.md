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
last_updated: 2026-07-28
---

# Agent Conduct

This document describes behavioral rules for an AI agent working in this repository. These rules describe underlying behavior, not specific tool names, because agent environments differ. Apply the intent of each rule using whatever equivalent mechanism your environment provides.

## Ask Questions

Ask a clarifying question through your environment's clarification mechanism when you are blocked on a material decision that cannot be resolved safely from local context. If a required output document is expected, record the question and its answer in that output document rather than only in conversation.

## Sub-agents Instance Per Role

In the flattened command model, this is close to a mechanical fact: every worker action is a fresh, isolated `Agent` dispatch containing only its composed prompt (the target, the action's own skill, its required inputs) — there is no shared context between actions to leak beyond what the orchestrating delivery-lead deliberately passes.

Outside a command-orchestrated run, apply the same discipline by hand: whenever a different execution role (each defined by its persona file under `agents/`) is assigned, instantiate a new, isolated sub-agent for that role rather than continuing in the same context, and track its progress via tasks in the active implementation plan.

- **Context Isolation:** Sub-agents operate with distinct context windows; spinning up a fresh agent per step prevents state leak and execution errors.
- **Strict Permissioning:** Enforcing role-based boundaries guarantees that an agent only has the exact permissions mandated by the active step's execution role.

## Use Scripts Where You Can

For repetitive, deterministic, or automatable work, prefer creating or updating a reusable script under this repository's own `bin/` folder (see [bin/README.md](../../bin/README.md)) instead of repeating manual reasoning. Write new scripts in Python — the established convention for this plugin's own tooling, and the one that keeps every script running the same way on any deploying machine, with no shell-specific dependency. Examples include but are not limited to: link validation, markdown linting, dead-link detection, and index generation. Always execute the script instead of repeating manual reasoning.

## Lazy File Reading

For files longer than approximately 150 lines, read only the relevant range rather than the entire file, when your environment's file-reading tool supports ranged or offset reads.

## Narrow Grep Search

Scope searches with specific file-type or path filters rather than searching the entire repository broadly.

## Structural Search Before Text Search

Reach for text search last, not first — pick the tool that understands the thing you're looking for:

- **Symbol navigation, type lookup, "where is X defined/used"**: prefer your environment's language-server or code-graph tool, when one is connected. Trust its answer rather than re-reading files to double-check it.
- **Syntax patterns, structural queries, multi-file mechanical refactors**: prefer a structural/AST-pattern tool over line-based text search when one is connected.
- **Literal text or comment matches explicitly asked for, or no structural tool is connected**: fall back to grep/rg.
- **This repository's own graph nodes (`graph/nodes/`)**: never grep them for anything beyond a literal string. Grep sees raw YAML/Markdown; it cannot resolve edges, statuses, or semantic rank. Use `kaizen.py graph query`/`get`/`context` (see [bin/README.md](../../bin/README.md)) instead — that is what those verbs exist for. Grep stays the right tool for this repository's own source (`bin/`, `skills/`, `commands/`, `agents/`).

## Precision Code Edits

Prefer targeted, minimal-diff edits over full-file rewrites when your environment supports them.

## Terse CLI Commands

Limit terminal output verbosity (errors-only builds, limited log or history output) to avoid flooding context.

## Durable State Pointers

State records and the per-run journal already record what happened — do not re-paste their content in conversational output; point to the target path or the journal instead. The same rule applies more generally: do not re-summarize or re-paste large plans or content in conversational output; point to the generated artifact or file instead.
