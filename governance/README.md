---
id: GUIDE-GOVERNANCE-README
title: "[GUIDE] Governance Index"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - governance
depends_on:
  - $root/README.md
related:
  - $root/README.md
last_updated: 2026-07-16
---

# Governance

This directory holds the operating rules for humans and AI agents working inside `$root/`: canonical ownership, metadata/lifecycle rules, quality gates, and the AI-contributor loading sequence.

## Index

| Document                                                   | Purpose                                                                                                                                                                 | Status   |
| ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| [documentation-governance.md](documentation-governance.md) | Canonical ownership boundaries, knowledge-layer/reference-direction rules, lifecycle statuses, state-record drift handling, and the business-rule/engineering-rule split | Approved |
| [quality-gates.md](quality-gates.md)                       | Acceptance-blocking audits (structure, metadata, old-path, manifest, vector) and stop conditions for documentation changes                                              | Approved |
| [ai-contributor-guide.md](ai-contributor-guide.md)         | Context-loading order and stage/role resolution sequence for an AI agent working in this repository                                                                     | Approved |
| [agent-conduct.md](agent-conduct.md)                        | Tool-agnostic contributor behavior rules: clarification, sub-agent-per-role isolation, script-first automation, lazy file reading, narrow search, precision edits, terse CLI output, and durable state pointers | Approved |

## Usage Rule

`documentation-governance.md` is the canonical owner for ownership/lifecycle policy; `quality-gates.md` is the canonical owner for acceptance-blocking checks; `ai-contributor-guide.md` is the canonical owner for load order; `agent-conduct.md` is the canonical owner for contributor behavior rules. Do not restate one document's rules inside another — link instead.
