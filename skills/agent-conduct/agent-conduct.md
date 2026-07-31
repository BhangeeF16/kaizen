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
last_updated: 2026-07-30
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

## Capability Model

Name what you need to *do*, then pick whatever provider your environment happens to have for it. Capabilities are stable; providers are not, and a provider that is absent on one machine must never make a rule unfollowable there.

Two different axes get confused constantly, so keep them apart:

- **Tool-provider capabilities** — the ones below. They select a *tool*. This section is their canonical owner.
- **Delivery capabilities** — planning, implementation, refactoring, code review, security review, testing, documentation, architecture analysis. These select a *persona*, not a tool. Their canonical owners are the persona files under `agents/` and the action sequences in `commands/*.process.yaml`. Do not restate them here.

| Capability | What it answers | Preferred providers | Always-available fallback |
| --- | --- | --- | --- |
| Repository Discovery | "what files exist, where" | the environment's glob/file-listing tool | shell listing |
| Semantic Search / Code Navigation | "where is X defined, what calls it, what type is this" | a connected language server (LSP) or code-graph server | Text Search |
| Structural Search | "find this syntax shape / apply this mechanical multi-file rewrite" | a connected AST-pattern tool | Text Search |
| Text Search | "find this literal string or comment" | the environment's regex search tool | line-oriented search in a shell |
| Knowledge Retrieval | "what does this project already know" | `kaizen.py graph query` / `get` / `context` over the project's graph nodes | Text Search over the graph path |
| Execution | "run this build, test, lint, container, or version-control command" | a token-filtering command proxy, when one is installed | direct shell invocation |
| Context Optimization | "this output or file is too big to hold" | a connected context-compression or offload server | ranged reads plus [Durable State Pointers](#durable-state-pointers) |
| Validation | "prove this actually works" | the project's own build/test/lint commands, run through Execution | none — an unproven claim is not evidence |

No provider on this list is required. Every row degrades to its fallback, and a missing provider is never a reason to skip the capability — only a reason to reach it more slowly. Do not name a specific vendor in a persona, skill, or process definition; name the capability and let this table resolve it.

## Search Strategy

Reach for text search last, not first — pick the provider that understands the thing you are looking for, and stop climbing as soon as one answers:

1. **Knowledge Retrieval** for anything the project has already decided or recorded. This repository's own graph nodes (`graph/nodes/`) are structured data: never search them as text for anything beyond a literal string, because a text match cannot resolve edges, statuses, or types. Use the graph verbs (see [bin/README.md](../../bin/README.md)) — that is what they exist for.
2. **Semantic Search** for symbols, definitions, callers, and types. Trust its answer rather than re-reading files to double-check it.
3. **Structural Search** for syntax patterns and mechanical multi-file refactors.
4. **Text Search** for literal strings, comments, and anything the earlier rungs cannot express — and for this repository's own plain source (`bin/`, `skills/`, `commands/`, `agents/`), where it is the right first choice.
5. **Minimal retrieval** — read only the ranges the earlier rungs pointed at, never whole files to confirm what a provider already told you.

Scope every search with a file-type or path filter rather than sweeping the whole repository. Retrieve the minimum that answers the question.

## Execution Capability

Run build, test, lint, container, version-control, and package-manager commands through the Execution capability rather than composing raw shell ad hoc. When the environment provides a token-filtering command proxy, route through it — including inside `&&` chains, where the tail of the chain is the part that floods context. When it does not, invoke the command directly; the discipline that survives either way is [Terse CLI Commands](#terse-cli-commands): errors-only output, bounded log and history length.

Execution never bypasses this plugin's guardrail hooks. A denied command is a decision, not an obstacle to route around with a different provider.

## Lazy File Reading

For files longer than approximately 150 lines, read only the relevant range rather than the entire file, when your environment's file-reading tool supports ranged or offset reads.

## Precision Code Edits

Prefer targeted, minimal-diff edits over full-file rewrites when your environment supports them.

## Terse CLI Commands

Limit terminal output verbosity (errors-only builds, limited log or history output) to avoid flooding context.

## Compose Before You Build

Before writing anything — a script, a rule, a procedure — check in this order whether it already exists:

1. **This plugin** — a skill under `skills/`, a persona under `agents/`, a bundled verb under `bin/`.
2. **Another installed plugin or connected server** — a reusable skill, agent, or capability provider already available in this environment. Compose it rather than restating its rules here. Reference it as optional: this plugin must stay fully functional when it is absent.
3. **The environment's own tools** — a capability from the [Capability Model](#capability-model) table.

Only when none of those cover it does new content get written, and then as the smallest thing that works.

New bundled code is the last resort, not the first. This plugin is Markdown (commands, skills, personas, templates) plus a thin mechanical guardrail layer; anything added to `bin/` must be a check no prose can guarantee — a mechanical gate, an allocation, or a generated artifact — never a procedure a skill could state. When something genuinely must be executable, write it in Python: the established convention for this plugin's own tooling, and the one thing that runs the same way on any deploying machine with no shell-specific dependency.

## Composable Skills

Other plugins installed in this environment may already own a rule this plugin would otherwise restate. Compose them; do not copy them. This is the canonical — and only — place where a specific outside skill is named, so that a persona or process definition never hard-depends on one.

Every entry here is **optional**. Check whether the skill is actually present before invoking it; when it is absent, the kaizen persona's own rules already cover the concern on their own, and nothing about the run changes.

| Concern | Composable skill, when installed | What it adds over the persona's own rules |
| --- | --- | --- |
| Minimality while producing work | `ponytail:ponytail` | Standard library and existing patterns before new code |
| "What should we delete" review pass | `ponytail:ponytail-review` | A dedicated over-engineering read, distinct from a correctness read |
| Whole-repository complexity sweep | `ponytail:ponytail-audit` | Repository-wide scope, which no single-slice review action has |
| Deferred-shortcut ledger | `ponytail:ponytail-debt` | Collects deliberate simplifications so a deferral stays tracked |
| Review comment density | `caveman:caveman-review` | One line per finding — location, problem, fix |
| Commit message shape | `caveman:caveman-commit` | Conventional Commits, no filler |
| Output verbosity | `caveman:caveman` | Compressed prose while technical substance stays exact |
| Delegated search and bounded edits | `caveman:cavecrew` | Compressed subagent results, so a long run's context lasts further |
| Structural Search rule syntax | an AST-pattern plugin's own skill | How to express the structural queries the capability table names |

Two hard rules for composition:

- **Never let a composed skill override a stop condition, a required output, or a gate decision.** Those belong to this plugin's persona and process definitions. An outside skill shapes *how* work is expressed; it never decides whether work passes.
- **Never compose an output-compression skill onto evidence.** Run journals, `run.yaml`, verification output, and security findings are recorded verbatim — a compressed artifact is not the artifact.

## Durable State Pointers

State records and the per-run journal already record what happened — do not re-paste their content in conversational output; point to the target path or the journal instead. The same rule applies more generally: do not re-summarize or re-paste large plans or content in conversational output; point to the generated artifact or file instead.
