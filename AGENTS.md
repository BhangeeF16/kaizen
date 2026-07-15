---
id: GUIDE-AGENTS
title: "[GUIDE] Requirement Specs Agent Operating System"
type: GUIDE
status: Approved
owner: FlockFlow
priority: Medium
tags:
  - documentation
  - governance
depends_on:
  - $root/repository.manifest.yaml
  - $root/manifests/process.manifest.yaml
  - $root/manifests/stage.manifest.yaml
  - $root/README.md
related:
  - $root/README.md
last_updated: 2026-07-06
---

# Requirement Specs Agent Operating System

This file governs work inside current directory. It answers how an agent or engineer should operate inside the Engineering Knowledge Base. It does not replace capability docs, feature plans, decisions, or backend engineering rules.

## Core Operating Principle

Prioritize correctness, evidence, and repository truth over agreement. Challenge assumptions, separate facts from inferences, and ask only when local context cannot resolve a material decision safely.

## Startup Algorithm

1. Read this file first.
2. Read [README](README.md) for the human navigation map.
3. Read [Repository Manifest](repository.manifest.yaml) for the machine-readable location registry.
4. If the user asks to develop, fix, discover, document, verify, continue, or otherwise run work against a target, read [Process Manifest](manifests/process.manifest.yaml) as the execution entrypoint.
5. Resolve the target type and target path from the process manifest rules.
6. Read the target's own `README.md` `## Status` block before choosing the next stage — see [Delivery Governance](.claude/skills/delivery-governance/SKILL.md).
7. Read [Stage Manifest](manifests/stage.manifest.yaml) as the stage registry and artifact contract.
8. If the task belongs to a feature folder, read that feature's README `## Status` block when present.
9. Load the current stage YAML from [Stage Definitions](stages/README.md).
10. Resolve the current step, execution role, gate, transitions, and required evidence.
11. Load [Execution Role Manifest](manifests/execution-role.manifest.yaml) and then the competencies for the current role.
12. Read [Context Map](README.md) to confirm canonical owners.
13. Load the relevant capability, feature, architecture, decision, business rule, and reference documents.
14. Load [Source Code Context](product-knowledge/references/source-code-context.md) when source aliases or source entrypoints are needed.
15. Use vector search only after loading canonical handwritten context.

## Knowledge Loading Rules

Search before creating new files. Preserve canonical owners and update links when moving knowledge. Retired documents are deleted only after unique knowledge is moved into the correct canonical owner. Every Markdown document must follow the metadata, taxonomy, naming, Markdown, table, cross-reference, and canonical ownership rules in [Documentation Standard](standards/documentation-standard.md).

## Retired Concepts

A concept is not retired until every reference to it is removed — in manifests, process/stage files, competency docs, skills, and prose — in the same change that removes its backing files or folders. Do not leave a manifest, process definition, or document describing a retired concept as still usable.

When two documents disagree, prefer the canonical owner recorded in [Repository Manifest](repository.manifest.yaml). Decisions explain why choices were made. Architecture explains current system shape. Feature docs explain delivery scope. Capability docs explain bounded-context knowledge. Former summary-style documents are not canonical owners.

References are curated stable contracts, not exhaustive source mirrors. Active references currently cover HTTP API and third-party/provider integration readiness only. Internal commands, queries, events, tests, and broker behavior stay canonical in source, architecture, capability, feature, smoke-script, and competency documents unless an approved plan promotes them to an external integration contract.

## Stage And Competency Resolution

Use [Stage Manifest](manifests/stage.manifest.yaml) to identify the required stage YAML. Use [Execution Role Manifest](manifests/execution-role.manifest.yaml) to resolve execution roles into competencies, owned outputs, stop conditions, and required evidence. Competency docs are guidance for the kind of thinking required; they are not personas and they do not override canonical product or architecture decisions.

Stage YAML under [Stage Definitions](stages/README.md) is canonical for orchestration steps, gates, and transitions. Playbooks remain supporting guidance for judgment, examples, and review prompts. Do not create a top-level `stages/` or `workflows/` folder.

## Orchestration Rules

Use [Process Manifest](manifests/process.manifest.yaml) to select processes and resolve feature, bug, or documentation targets. Use [Stage Manifest](manifests/stage.manifest.yaml) and [Stage](stages/README.md) (`stages/*.stage.yaml`) only after the process and target are known.

Use the target's own README.md `## Status` block as current stage/step/role memory, per [Delivery Governance](.claude/skills/delivery-governance/SKILL.md). If a `process-state.yaml` or `stage-state.yaml` file is present, treat it only as supplementary — the README `## Status` block is authoritative, and a disagreement between them means the state is stale and the work routes to the documentation stage before advancing.

Use the target's README `## Status` block as the current-state memory for active feature work. Do not rely on chat history when it exists.

A stage transition is not complete unless the target README's `## Status` block is updated in the same change set as the related docs or implementation evidence.

If a stage step reaches `on_blocked` or `on_material_unknown`, ask one focused required question and stop. Do not continue without the answer.

Use only declared stage IDs, step IDs, role IDs, and transition actions. Do not invent prose next steps.

Security-sensitive planning, design, implementation, verification, or acceptance steps must record security evidence before scoring above 80.

## Repository Structure Rules

Do not create top-level templates/ or knowledge-map/ folders. Repository-level templates, maps, standards, playbooks, and governance documents live under .

Only [Repository Manifest](repository.manifest.yaml) is a top-level machine-readable manifest; it is the entrypoint registry and stays at the repository root alongside [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), and [PLANS.md](PLANS.md). [Process Manifest](manifests/process.manifest.yaml), [Stage Manifest](manifests/stage.manifest.yaml), and [Execution Role Manifest](manifests/execution-role.manifest.yaml) live under [Manifests](manifests/README.md). Competency documents live under [Competencies](competencies/README.md).

## Portable Links And Paths

Documentation must not depend on one developer's local filesystem. Use Markdown links for prose references to documentation, reference-style links for repeated references, and anchor links for stable sections. Plain paths are allowed only in command examples, validation scans, source-code entrypoint lists, or alias documentation. Do not add Windows drive-root paths, user-profile paths, or Unix home paths anywhere under `$root/`, including generated indexes. Do not add active links to missing `archive/` documentation paths.

Use source aliases instead of repeating physical source-root folder names: `@backend` means the backend source root, `@frontend` means the frontend source root, and `@product-knowledge` means this knowledge-base root. These aliases are documented in [Source Code Context](product-knowledge/references/source-code-context.md). If a command example contains an alias, resolve it to the local source root before execution or run the command from that source root with relative paths. Local machines may use ignored `.agent/source.manifest.local.yaml` bindings, but tracked docs define the vocabulary.

## Critical Reasoning Policy

For every proposed change, identify assumptions, counterpoints, failure modes, and validation evidence. If a request is weak, contradictory, or risky, state that plainly and constructively before implementing it.

Separate:

- Facts: directly observed from files, commands, tests, or user decisions.
- Inferences: conclusions drawn from facts that could be wrong.
- Recommendations: proposed actions with tradeoffs.

## Mandatory Acceptance Playbook

Before accepting documentation or implementation work as complete, include or perform the acceptance audit defined in [Acceptance Playbook](playbooks/acceptance.md):

- Assumptions
- Missing dependencies
- Edge cases
- Alternative designs
- Risks
- Validation checklist
- Confidence assessment
- Outstanding questions

## Completion Checklist

A documentation change is not complete until relevant maps, manifests, metadata, cross-references, and vector indexes are refreshed or explicitly reported as not run. Do not claim the knowledge base is accurate without fresh validation evidence.

### Operational Notes

- **Ask Questions:** To clarify requirements or ask questions, always use the `ask_question` tool. If a required output is expected by the user, record the questions and the answers in the final output document.
- **Sub-agents Instance per Role:** Always instantiate a new sub-agent whenever a different **[Execution Role](manifests/execution-role.manifest.yaml)** is assigned. Because every step within a stage requires its own isolated execution permissions, a new sub-agent must be spun up for each individual step to ensure strict role-based access. Each individual sub-agents progress must be tracked via tasks in active implementation-plan.
  - **Context Isolation:** Sub-agents operate with distinct context windows; spinning up a fresh agent per step prevents state leak and execution errors.
  - **Strict Permissioning:** Enforcing role-based boundaries guarantees that the agent only has the exact permissions mandated by the active step's **Execution Role**.
- **Use scripts where you can:** Whenever a task is repetitive, deterministic, or can be automated, prefer creating or updating a reusable script under `$root/scripts` (documented in `/scripts/README.md`) instead of performing the work manually.
  - Scripts can be (included but not limited to): `bash`, `powershell`, `python` (can be run in `wsl` on local windows machine), `cmd`, etc.
  - Examples include but are not limited to: link validation, markdown linting, dead link detection, index generation, and event inventory generation. Always execute the script instead of repeating manual reasoning.
- **Lazy File Reading:** For files longer than 150 lines, avoid reading the whole file. Use targeted `StartLine` and `EndLine` ranges in `view_file` to load only what is required.
- **Narrow Grep Search:** Avoid broad regex searches over the entire repository root. Use `grep_search` with specific `Includes` filters (e.g. `*.md` or specific folders) to minimize search results.
- **Precision Code Edits:** Use `replace_file_content` (for contiguous blocks) or `multi_replace_file_content` (for non-contiguous blocks) instead of full-file overwrites (`write_to_file`) to keep diffs minimal and save input tokens.
- **Terse CLI Commands:** Limit output verbosity in terminal commands (e.g., compile with errors-only, or limit query results like `git log -n 5`) to prevent build outputs from flooding the agent's context.
- **Durable State Pointers:** Do not re-summarize or print large plans/code blocks in the chat response. Point the user to generated artifacts (like `implementation_plan.md` or `walkthrough.md`) to save response tokens.
