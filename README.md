---
id: GUIDE-README
title: "[GUIDE] Guides Index & Orchestration Manual"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - guides
  - maps
  - strategy
  - execution
depends_on:
  - AGENTS.md
  - repository.manifest.yaml
  - manifests/stage.manifest.yaml
  - manifests/execution-role.manifest.yaml
related:
  - AGENTS.md
last_updated: 2026-07-16
---

# Guides Index & Orchestration Manual

This directory contains repository governance, standards, playbooks, process definitions, templates, maps, manifests, competencies, and retrieval strategy for this knowledge base.

> This repository may be one component composed by an external orchestrator on the maintainer's machine. Treat this document as complete and sufficient on its own.

## 1. Directory Index

- [Governance](governance/README.md): operating rules for humans and AI agents.
- [Standards](standards/README.md): naming, metadata, taxonomy, Markdown, and cross-reference standards.
- [Playbooks](playbooks/README.md): stage-aligned guidance for planning, design, implementation, verification, acceptance, debugging, documentation, and knowledge maintenance.
- [Processes](processes/README.md): process definitions that choose which stages run for feature, bug, documentation, and verification targets.
- [Manifests](manifests/README.md): [Process](manifests/process.manifest.yaml), [Stage](manifests/stage.manifest.yaml), and [Execution Roles](manifests/execution-role.manifest.yaml) — machine-readable orchestration entrypoints.
- [Templates](templates/README.md): reusable Knowledge Object templates.
- [Competencies](competencies/README.md): reusable work-type guidance loaded through `manifests/stage.manifest.yaml`.
- [Tooling](tooling/README.md): the orchestrate conductor — schema lint, state checkpointing, and single-step harness runs for the process/stage rulebook.
- **Merged Manual Sections:**
  - [Knowledge &amp; Repository Entrypoints](#2-knowledge-and-repository-entrypoints): canonical source map.
  - [Retrieval &amp; Search Strategy](#3-retrieval-and-search-strategy): how to find and validate knowledge.
  - [Context Loading Order](#4-context-loading-order): general task and stage automation loading orders.
  - [Development &amp; Engineering Workflows](#5-development-and-engineering-workflows): capability creation, coding, feature slicing, and UI rules.
  - [Role Profiles &amp; Stage Sequencing](#6-role-profiles-and-stage-sequencing): execution role maps and sequences.
  - [Dependency Map](#7-dependency-map): milestone and architectural dependency mappings.

---

## 2. Knowledge and Repository Entrypoints

The repository operating entrypoints are `AGENTS.md`, `repository.manifest.yaml`, and `manifests/stage.manifest.yaml`.

- **Internal Workings:** Internal messaging, commands, queries, and tests remain canonical in architecture, capability, feature, source, and competency documents unless promoted to an accepted external integration contract.
- **Non-active summary files:** Memory is not an active canonical owner. Current facts belong to the canonical owner folders. Generated local search infrastructure lives in `vector/`.

---

## 3. Retrieval and Search Strategy

Start with `AGENTS.md`, `Repository Manifest`, `Process Manifest`, `Stage Manifest`, and this README. Then load the canonical owner for the topic. Search `vector/` when the map points to a broad area or when exact terms are needed.

- **Document Conflict Resolution:** When two documents disagree, prefer the document in the canonical owner folder. ADRs explain why a decision exists; architecture documents explain current system shape; feature-slice documents explain delivery scope; capability documents explain bounded-context knowledge.
- **Competencies Guidance:** Use [competencies](competencies/README.md) for reusable work guidance only. Competency documents do not replace canonical capability, feature-slice, architecture, decision, business-rule, or API reference sources.
- **No Summary Retrievals:** Do not retrieve from removed summary documents. Durable context was canonicalized into decisions, architecture, capabilities, business rules, references, and guides.
- **Standards:** For documentation-writing rules, retrieve [Documentation Standard](standards/documentation-standard.md).
- **Source Aliases:** For source aliases such as `@backend`, `@frontend`, and `@product-knowledge`, The optional `.agent/source.manifest.local.yaml` file resolves aliases locally but is not tracked canonical knowledge.

### Vector Search Workflow

Use the local search script when you need targeted context:

```powershell
powershell -ExecutionPolicy Bypass -File $root\vector\search-vector-db.ps1 -Query "tenant context headers"
```

Good query patterns:

- `"Milestone 0R exit criteria"`
- `"Kafka outbox persistence audit"`
- `"FarmOps house route"`
- `"TenantScopedRepositoryBase paging"`
- `"SSO tenant identity provider"`
- `"Kafka RabbitMQ notifications orchestration"`
- `"ADR-029 Kafka command replay"`
- `"ADR-028 Minimal API migration"`
- `"Milestone 10 React TypeScript OpenAPI UI"`

Use `-Kind` when you need a narrower source:

- `-Kind requirements`
- `-Kind source`
- `-Kind shared`
- `-Kind tests`

---

## 4. Context Loading Order

### General Context Load Order

For any non-trivial task, load context in this order:

1. [README](../README.md)
2. [AGENTS](../AGENTS.md)
3. [Guides Index (this README)](README.md)

Use `vector/` only after loading the relevant canonical documents or when targeted search is needed.

### Stage Automation Context Load Order

For process and stage automation, when the user requests a process (e.g. develop, fix, discover, document, verify, or continue):

1. When the conductor (`tooling/orchestrate/`) is installed: run `orchestrate state show --target <path>` (or, in a conductor-driven `run-step`, read the mission envelope it assembles) — this resolves the process, current target Status, stage, step, role, and competencies to load in one step, since the envelope carries all of it already.
2. Without the conductor: [Process Manifest](manifests/process.manifest.yaml) for the selected process, then [Process Definitions](processes/README.md); the current target's README `## Status` block when present (see [Delivery Governance](competencies/delivery-governance.md)); [Stage Manifest](manifests/stage.manifest.yaml) and the current stage YAML under [Stage Definitions](stages/README.md); [Execution Role Manifest](manifests/execution-role.manifest.yaml) and the current role's competencies under [competencies](competencies/README.md).
3. Canonical feature, capability, architecture, decision, business-rule, and reference owners.

---

## 5. Development and Engineering Workflows

### When Adding Code

Before code edits:

- Search for the existing feature pattern.
- Read the relevant application command/query files.
- Read the aggregate and event files.
- Read the EF configuration and migration pattern.
- Read route tests and integration tests.

After code edits:

- Run build/tests when feasible.
- Update planning docs only when architecture or delivery direction changes.
- Run `update-vector-db.ps1` so the generated vector index includes the new code/docs.

### When Planning A Feature Slice

Use this sequence:

1. **Business Analyst Lens:** What user workflow must work?
2. **Solution Architect Lens:** Which bounded context owns it, what data/events/apis are needed?
3. **Delivery Lead Lens:** What is the smallest deliverable slice and exit criteria?
4. **Senior Engineer Lens:** What code pattern, tests, and migrations prove it?

This work should not skip from high-level planning directly to broad implementation. Implement a verified vertical slice first.

### When Maintaining Knowledge

Run the updater after meaningful changes:

```powershell
powershell -ExecutionPolicy Bypass -File $root\vector\update-vector-db.ps1
```

Update canonical owners when:

- A decision is locked or rejected.
- A feature slice's exit criterion changes.
- A capability gains a new aggregate or workflow.
- A shared library boundary changes.
- A coding preference changes.
- A risk or gap becomes important enough to carry forward.

Use canonical owners directly; removed quick-load summaries are not active loading targets. Generated files under `indexes/` should not be hand-edited.

---

## 6. Role Profiles And Stage Sequencing

### Purpose & Interpretation

Roles are stage execution modes. They are not product IAM roles, tenant roles, job titles, or a replacement for canonical competency documents. Competencies remain reusable lenses; role profiles decide which lenses to load and what evidence a pass must produce.
[Execution Role Manifest](manifests/execution-role.manifest.yaml) is the canonical machine-readable role registry. This guide explains how to interpret role passes and when to keep role sets small.

### Role Profiles Mapping

| Role Profile              | Competency Bundle                                             | Owns                                                                                                                           | Must Not Own                                                                                             |
| :------------------------ | :------------------------------------------------------------ | :----------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------- |
| **Business Analyst**      | business-analysis, UX, documentation                          | PRD-style requirements, functional requirements, business-process review, actors, acceptance criteria, open questions          | Technical architecture, database design, implementation sequencing                                       |
| **Solution Architect**    | architecture, security, operations, performance               | Technical design, NFR review, integration design, data ownership, required diagrams, ADR impact                                | Business truth, unapproved product scope, implementation code                                            |
| **Team Lead**             | architecture, testing, documentation, relevant dev competency | Stage sequencing, implementation slicing, role-pass ordering, readiness decision, final acceptance judgment                    | Bypassing evidence, overriding canonical owners without update                                           |
| **DB Administrator**      | backend, performance, operations                              | Schema and migration review, data validation and integrity constraints, query and index optimization, backup/recovery runbooks | Business rule interpretation, product requirement changes, application/business logic implementation     |
| **Backend Developer**     | backend, testing, security                                    | Minimal API, CQRS/MediatR, persistence, audit/outbox, brokers, backend tests                                                   | Product requirement changes, frontend UX decisions                                                       |
| **Frontend Developer**    | frontend, UX, testing                                         | UI flow, API consumption, client state, role-aware screen behavior                                                             | Backend data ownership, server-side authorization policy                                                 |
| **QA Engineer**           | testing, business-analysis, operations                        | Test plan, acceptance evidence, edge cases, failure-path validation, regression scope                                          | Defining new business rules without BA review                                                            |
| **DevOps/Ops**            | operations, security, performance                             | Local/runtime readiness, Docker/compose, health checks, broker operations, observability, deployment readiness                 | Product behavior or domain rule changes                                                                  |
| **Documentation Steward** | documentation, relevant domain competency                     | Canonical ownership, metadata, links, manifests, vector refresh, documentation acceptance audit                                | Inventing facts not present in canonical owners                                                          |
| **Security Reviewer**     | security, architecture, testing                               | Authentication, authorization, permission precedence, tenant isolation, secret handling                                        | Broad product workflow approval without BA and architecture review                                       |
| **UI/UX Developer**       | visual-design, UX                                             | Design tokens/palette/themes, typography/spacing/iconography, style guide, wireframes, prototypes, Figma file ownership        | API consumption architecture, client state decisions, business rule interpretation, technical NFR review |

### Standard Stage Sequence

Use this sequence for implementation plans unless the plan explains a smaller safe sequence:

1. **Business Analyst:** Confirm the PRD-style module scope, functional requirements, business-process flow, actors, business rules, assumptions, open questions, and acceptance criteria.
2. **Solution Architect:** Transform accepted requirements into technical design, NFR review, ownership boundaries, integration design, required diagrams, and architecture risks.
3. **Team Lead:** Slice the work into the smallest useful implementation sequence, define stop conditions, and assign role passes.
4. **Developers & DB Administrator:** Implement only the approved slice (Backend Developer, DB Developer, Frontend Developer).
5. **QA Engineer:** Prove acceptance criteria, edge cases, failure paths, and regression scope.
6. **DevOps/Ops:** Prove runtime readiness when compose, brokers, health checks, observability, or deployment behavior is involved.
7. **Documentation Steward:** Update canonical owners, manifests, links, evidence, and vector indexes.
8. **Team Lead:** Perform final acceptance judgment using validation evidence and the acceptance audit.

### Planning and Design Role Passes

Planning/design work must not jump straight to implementation. Use these passes:

- **Business scope (BA):** PRD-style scope, functional requirements, business rules, actors, user/workflow impact, acceptance criteria.
- **NFR and feasibility (SA):** NFR review, technical feasibility, architecture alternatives, data/integration ownership.
- **Diagram review (SA):** Required Mermaid sequence diagrams, plus component/deployment/data-flow diagrams when they clarify ownership.
- **Visual design (UI/UX Developer):** design tokens, palette, wireframes, prototypes — UI-bearing capabilities only, gated by human approval before detailed prototypes.
- **DB Review (DBA):** Required ERDs.
- **Delivery slice (TL):** Implementation sequence, validation gates, stop conditions.
- **Canonicalization (Doc Steward):** Links to canonical feature, capability, architecture, decision, business-rule, and reference owners.

### Implementation Role Passes Language

Implementation plans should use explicit role language when the pass matters:

```text
Acting as Business Analyst:
- confirm functional requirements
- identify business rules
- define acceptance criteria

Acting as Solution Architect:
- review ownership boundaries
- define technical design
- add required diagrams
- identify NFR risks

Acting as DB Developer/Administrator:
- create efficient and optimized DB structure and ERDs.
- optimize the DB to have required indexes
- implement DB slice

Acting as Backend Developer:
- implement API/domain/persistence/messaging slice

Acting as QA Engineer:
- prove acceptance criteria and edge cases

Acting as Team Lead:
- decide whether evidence is enough to move forward
```

Do not require every role for every small task. A narrow documentation typo may need only Documentation Steward. A broker or orchestration change usually needs Business Analyst, Solution Architect, Backend Developer, QA Engineer, DevOps/Ops, Documentation Steward, and Team Lead.

### PRD and Design Boundary

- The PRD-style output belongs to Business Analyst work. It captures the problem, actors, functional requirements, business rules, workflow, constraints, assumptions, open questions, and acceptance criteria.
- The technical design belongs to Solution Architect work. It converts accepted requirements into system boundaries, APIs, persistence, messaging, auth, NFRs, diagrams, and tradeoffs.
- Do not call the PRD the technical design. Do not let architecture invent business scope to make a design look complete.
- The visual design system belongs to UI/UX Developer work. It converts accepted requirements into tokens, palette, typography, wireframes, and prototypes — a creative/visual lens, distinct from both the PRD (business truth) and the technical design (system boundaries, APIs, NFRs).

### NFR Ownership

- Business Analyst gathers business-level NFR expectations, such as reporting freshness, audit expectations, availability expectations, operational workflows, and usability constraints.
- Solution Architect owns technical NFR review and tradeoffs, including performance, security, reliability, scalability, observability, data retention, backup/recovery, and deployment/runtime constraints.
- QA Engineer turns NFRs into validation evidence when feasible.

### Stop Conditions

Stop and ask for clarification or update canonical owners when:

- Business Analyst cannot identify the actor, business outcome, or acceptance criteria.
- Solution Architect finds unclear capability ownership, cross-database coupling, missing auth boundary, missing NFR decision, or missing required sequence diagram.
- Team Lead cannot define a small implementation slice with validation gates.
- QA Engineer cannot map acceptance criteria to tests, smokes, or terminal validations.
- Documentation Steward finds duplicate canonical owners or missing metadata/links.
- UI/UX Developer cannot trace a wireframe/prototype to an approved FR/user-story, or a `design-system.md` update is about to ship without recorded HITL approval.

---

## 7. Stage Retrieval Hints

- For process orchestration such as `develop feature 00A`, `fix bug 012A`, `discover`, `document`, or `verify`, load [Process Manifest](manifests/process.manifest.yaml) and [Process Definitions](processes/README.md) before stage execution.
- For planning or feature discovery, load [Planning](playbooks/planning.md).
- For capability drift, repository drift, or generated-index maintenance, load [Knowledge Maintenance](playbooks/knowledge-maintenance.md).
- For design and architecture review, load [Design](playbooks/design.md).
- For implementation readiness or execution, load [Implementation](playbooks/implementation.md).
- For verification and evidence review, load [Verification](playbooks/verification.md).
- For documentation updates, load [Documentation](playbooks/documentation.md).
- For acceptance audit, load [Acceptance](playbooks/acceptance.md).
- For "role profiles" or "stage sequencing", load this README.md.
