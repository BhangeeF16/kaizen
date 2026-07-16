---
id: GUIDE-AGENTS
title: "[GUIDE] AI Orchestration Agent Operating System"
type: GUIDE
status: Approved
owner: FlockFlow
priority: Medium
tags:
  - documentation
  - governance
depends_on:
  - repository.manifest.yaml
  - manifests/process.manifest.yaml
  - manifests/stage.manifest.yaml
  - README.md
related:
  - README.md
  - scripts/README.md
last_updated: 2026-07-16
---

# AI Orchestration Agent Operating System

This file governs work inside current directory. It answers how an agent or engineer should operate inside the Engineering Knowledge Base. It does not replace capability docs, feature plans, decisions, or backend engineering rules.

> This repository may be one component composed by an external orchestrator on the maintainer's machine. Treat this document as complete and sufficient on its own.

## Core Operating Principle

Prioritize correctness, evidence, and repository truth over agreement. Challenge assumptions, separate facts from inferences, and ask only when local context cannot resolve a material decision safely.

## Startup Algorithm

1. Read this file first.
2. Read [README](README.md) for the human navigation map.
3. Read [Repository Manifest](repository.manifest.yaml) for the machine-readable location registry.
4. If the user asks to develop, fix, discover, document, verify, continue, or otherwise run work against a target: when the conductor (`tooling/orchestrate/`) is installed (if not installed try installing it and then), run `orchestrate state show --target <path>` to resolve the target's current stage/step/role and any drift in one command — in a conductor-driven `run-step`, the mission envelope already carries the stage/step/role/competency context, so this resolution is done for you. Without the conductor installed, resolve it manually: [Process Manifest](manifests/process.manifest.yaml) to find the process and target type/path; the target's own README `## Status` block (see [Delivery Governance](competencies/delivery-governance.md)); [Stage Manifest](manifests/stage.manifest.yaml) and the current stage YAML under [Stage Definitions](stages/README.md) for the step's gate, transitions, and required evidence; [Execution Role Manifest](manifests/execution-role.manifest.yaml) for the competencies the current role loads.
5. Read [Context Map](README.md) to confirm canonical owners.
6. Load the relevant capability, feature, architecture, decision, business rule, and reference documents.
7. Use vector search only after loading canonical handwritten context.

## Knowledge Loading Rules

Search before creating new files. Preserve canonical owners and update links when moving knowledge. Retired documents are deleted only after unique knowledge is moved into the correct canonical owner. Every Markdown document must follow the metadata, taxonomy, naming, Markdown, table, cross-reference, and canonical ownership rules in [Documentation Standard](standards/documentation-standard.md).

## Retired Concepts

A concept is not retired until every reference to it is removed — in manifests, process/stage files, competency docs, skills, and prose — in the same change that removes its backing files or folders. Do not leave a manifest, process definition, or document describing a retired concept as still usable. Use [Scripts](scripts/README.md)'s `find-references.ps1` to locate every reference to the retired concept, deleted file, or hardcoded sibling-repo name, `remove-matching-content.ps1` to bulk-remove a repeated retired pattern (line, section, table row, or YAML key) in one pass, and `find-references.ps1` again afterward to confirm none remain before calling the retirement complete.

When two documents disagree, prefer the canonical owner recorded in [Repository Manifest](repository.manifest.yaml). Decisions explain why choices were made. Architecture explains current system shape. Feature docs explain delivery scope. Capability docs explain bounded-context knowledge. Former summary-style documents are not canonical owners.

References are curated stable contracts, not exhaustive source mirrors. Active references currently cover HTTP API and third-party/provider integration readiness only. Internal commands, queries, events, tests, and broker behavior stay canonical in source, architecture, capability, feature, smoke-script, and competency documents unless an approved plan promotes them to an external integration contract.

## Stage And Competency Resolution

Use [Stage Manifest](manifests/stage.manifest.yaml) to identify the required stage YAML. Use [Execution Role Manifest](manifests/execution-role.manifest.yaml) to resolve execution roles into competencies, owned outputs, stop conditions, and required evidence. Competency docs are guidance for the kind of thinking required; they are not personas and they do not override canonical product or architecture decisions.

Stage YAML under [Stage Definitions](stages/README.md) is canonical for orchestration steps, gates, and transitions. Playbooks remain supporting guidance for judgment, examples, and review prompts. Do not create a top-level `stages/` or `workflows/` folder.

## Orchestration Rules

Use [Process Manifest](manifests/process.manifest.yaml) to select processes and resolve feature, bug, or documentation targets. Use [Stage Manifest](manifests/stage.manifest.yaml) and [Stage](stages/README.md) (`stages/*.stage.yaml`) only after the process and target are known.

Use the target's own README.md `## Status` block and, when present, `process-state.yaml` as current stage/step/role memory, per [Delivery Governance](competencies/delivery-governance.md). Where the conductor (`tooling/orchestrate/`) is installed and initialized against a target, `process-state.yaml` is authoritative and the README `## Status` block is a generated projection the conductor renders — never hand-edited. An out-of-band edit to either record is a documentation defect, detected by `orchestrate state check` rather than by cross-record disagreement routing work to the documentation stage. In a conductor-less environment, or before a target is initialized, update both records together by hand, in the same change set.

Use the target's README `## Status` block as the current-state memory for active feature work. Do not rely on chat history when it exists.

A stage transition is not complete unless the target README's `## Status` block is updated in the same change set as the related docs or implementation evidence.

If a stage step reaches `on_blocked` or `on_material_unknown`, ask one focused required question and stop. Do not continue without the answer.

Use only declared stage IDs, step IDs, role IDs, and transition actions. Do not invent prose next steps.

When the conductor is installed, stage/process state transitions go through `orchestrate transition`; hand-editing the Status block or `process-state.yaml` is a documentation defect. This is the tool-first rule: the conductor exists precisely so that "did this transition happen legally" is a mechanical question, not a judgment call an agent re-derives every time.

Security-sensitive planning, design, implementation, verification, or acceptance steps must record security evidence before scoring above 80.

For contributor conduct rules (clarification behavior, sub-agent instantiation per role, script-first automation, file-reading and search discipline, terse CLI output, and durable state pointers), see [Agent Conduct](governance/agent-conduct.md).

## Repository Structure Rules

Do not create top-level templates/ or knowledge-map/ folders. Repository-level templates, maps, standards, playbooks, and governance documents live under `$root/`.

Only [Repository Manifest](repository.manifest.yaml) is a top-level machine-readable manifest; it is the entrypoint registry and stays at the repository root alongside [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md). [Process Manifest](manifests/process.manifest.yaml), [Stage Manifest](manifests/stage.manifest.yaml), and [Execution Role Manifest](manifests/execution-role.manifest.yaml) live under [Manifests](manifests/README.md). Competency documents live under [Competencies](competencies/README.md).

## Portable Links And Paths

Documentation must not depend on one developer's local filesystem. Use Markdown links for prose references to documentation, reference-style links for repeated references, and anchor links for stable sections. Plain paths are allowed only in command examples and validation scans. Do not add Windows drive-root paths, user-profile paths, or Unix home paths anywhere under `$root/`, including generated indexes. Do not add active links to missing `archive/` documentation paths.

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
