---
id: COMPETENCY-README
title: "[COMPETENCY] Competency Index"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
depends_on:
  - $root/manifests/stage.manifest.yaml
related:
  - $root/AGENTS.md
last_updated: 2026-07-16
---

# Competencies

Competencies are reusable work-type guides for agents and engineers. They help decide what to inspect, what risks to challenge, and what evidence to collect for a task. They do not replace canonical architecture, capability, feature, decision, business-rule, or reference documents.

Load competencies only when `stage.manifest.yaml` or the task requires them. Use the smallest useful set.

Execution role composition is defined in `execution-role.manifest.yaml`. Competencies remain reusable lenses. Do not add team roles as competency files unless a role introduces a genuinely new reusable work lens. Compose existing competencies into role passes instead.

## Available Competencies

- [architecture](architecture.md): bounded contexts, runtime topology, data ownership, messaging, and ADR impact.
- [backend](backend.md): .NET capability services, Minimal APIs, CQRS/MediatR, persistence, audit/outbox, brokers, and backend smokes.
- [frontend](frontend.md): future frontend architecture and API dependency planning; no implementation before Milestone 10 approval.
- [testing](testing.md): unit/integration/smoke/acceptance validation strategy.
- [security](security.md): Platform-issued JWTs, request-time authorization, permission precedence, resource scopes, and secrets.
- [documentation](documentation.md): metadata, taxonomy, manifests, maps, vector refresh, and acceptance audit.
- [business-analysis](business-analysis.md): requirements, business rules, paid-pilot scope, accountant workflow, and open questions.
- [operations](operations.md): Docker Compose, health/docs/swagger, broker operations, DLQ smoke, and runtime readiness.
- [performance](performance.md): backend/runtime performance risk, database indexes, broker throughput, and smoke bottlenecks.
- [ux](ux.md): role-aware journeys, current-user/self-service flows, operational usability, and future UI discovery.
- [visual-design](visual-design.md): design tokens, color palette, typography, iconography, style guides, wireframes, and prototypes for the UI capability.
- [delivery-governance](delivery-governance.md): the README `## Status` block contract, `process-state.yaml` authority, and the transition journal.
- [reasoning](reasoning.md): decomposition method, High/Medium/Low confidence convention, self-critique pass, and capturing a lesson from a mistake.

## Standard Sections

Every competency guide should contain:

- When To Load
- Required Context
- Source Paths To Inspect
- Questions To Challenge
- Common Failure Modes
- Validation Evidence
- Related Stages

## Guardrail

If a competency and a canonical feature, capability, architecture, decision, business-rule, or API reference document disagree, prefer the canonical document and update the competency after verification.

## Role Composition

Use [Execution Role Manifest](../manifests/execution-role.manifest.yaml) when a stage needs explicit passes such as Business Analyst, Solution Architect, Team Lead, Backend Developer, Frontend Developer, QA Engineer, DevOps/Ops, Documentation Steward, or Security Reviewer. Use [Role Profiles And Stage Sequencing](../README.md) for human interpretation guidance.
