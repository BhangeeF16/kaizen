---
id: COMPETENCY-ARCHITECTURE
title: "[COMPETENCY] Architecture"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - architecture
depends_on:
  - $root/AGENTS.md
related:
  - $root/README.md
last_updated: 2026-07-18
---

# Architecture Competency

Use this competency for technical design, NFR review, cross-cutting design, bounded-context boundaries, persistence ownership, messaging, runtime shape, diagrams, and ADR impact analysis.

## When To Load

Load this for:

- Capability boundary, bounded-context, or ownership decisions.
- Technical design after PRD-style requirements are accepted.
- Functional feasibility review without taking ownership of business truth.
- Nonfunctional requirement review and tradeoff decisions.
- Integration design across capabilities, brokers, or external providers.
- Kafka/RabbitMQ, outbox, inbox, replay, DLQ, or orchestration design.
- Minimal API host and shared `Platform.Hosting` convention changes.
- Database ownership, migration, cross-capability read, or reporting design.
- ADR, technical design, component diagram, deployment diagram, data-flow diagram, and sequence diagram review.
- Sequence diagram review for cross-capability, messaging, orchestration, auth, external-provider, and multi-state flows.

## Required Context

- [Documentation Standard](../../documentation-standards/documentation-standard.md#mermaid-sequence-diagram-rules)
- [Role Profiles And Stage Sequencing](../../../README.md#6-role-profiles-and-stage-sequencing)

## Source Paths To Inspect

- `@backend/solution/src/*`
- `@backend/solution/shared/FlockFlow.Platform.Hosting`
- `@backend/solution/shared/FlockFlow.Platform.Core.*`
- `@backend/solution/sdk/FlockFlow.Sdk.Kafka`
- `@backend/solution/sdk/FlockFlow.Sdk.RabbitMQ`
- `@backend/docker-compose.yml`

## Questions To Challenge

- Is this crossing a capability boundary because it is truly shared, or because it is convenient?
- Are PRD-style requirements accepted enough to design against, or is architecture guessing business intent?
- Which NFRs affect the design: security, reliability, performance, observability, scalability, data retention, recovery, or deployment?
- Is a new abstraction removing real duplication, or creating a private framework?
- Does the design preserve database-per-capability ownership?
- Does orchestration own cross-capability workflow state without stealing capability-owned business facts?
- Is Kafka being used deliberately for replayable facts and targeted commands?
- Is RabbitMQ limited to work queues, retry, and DLQ behavior?
- Does the design need a sequence diagram to make ordering, ownership, retry, or idempotency understandable?
- Are component, deployment, or data-flow diagrams needed to explain runtime ownership or trust boundaries?

## Technical Design Output Rules

When acting as Solution Architect, produce or review a technical design only after Business Analysis has clarified the PRD-style requirements or recorded the remaining open questions.

The technical design should include:

- capability and bounded-context ownership;
- API, messaging, persistence, and integration boundaries;
- NFR review and tradeoffs;
- required Mermaid sequence diagrams under the [Documentation Standard](../../documentation-standards/documentation-standard.md#mermaid-sequence-diagram-rules);
- component, deployment, or data-flow diagrams when they clarify ownership, runtime shape, or trust boundaries;
- alternatives considered and why they were rejected;
- validation strategy and acceptance risks.

Architecture may reject or challenge requirements as infeasible, incomplete, risky, or contradictory. It must not invent new business scope to make the design look complete.

## NFR Review Rules

Architecture owns technical NFR review. At minimum, check:

- security and tenant isolation;
- authorization and permission evaluation;
- reliability, retry, replay, idempotency, and DLQ behavior;
- performance, throughput, query shape, and indexing implications;
- observability, health checks, and operational recovery;
- data ownership, retention, migration, and backup/recovery;
- deployment/runtime constraints.

## Materiality Triggers — When To Stop And Ask

Generalizes the one hardcoded, non-negotiable human-approval checkpoint this workspace already has — `skills/design/stage.yaml`'s `visual_design` step, where a human must explicitly approve the UI design system before `detailed_prototypes` starts (`on_pass` / `on_pass_with_risks`: `stop_for_manual_approval`), no self-certified pass allowed. The following assumptions are always material for Solution Architect work in the same way: when a design decision matches one of them, stop and raise a required question (see [Reasoning](../../reasoning/reasoning.md)) rather than inferring an answer and proceeding, regardless of how confident the inference feels.

- An assumption that would change which capability owns a piece of data — which capability's database a fact is written to, or which capability is authoritative for it.
- An assumption about which existing service is the system of record for a fact, when more than one already-running service plausibly stores it.
- An assumption that changes a public API contract another capability, the frontend, or an external caller already depends on — a request/response field, a status code's meaning, or an event schema already consumed elsewhere.

Each of these is checkable against the design in hand: either the design decision matches one of the three, in which case a required question is mandatory, or it does not, in which case ordinary inference is fine.

## Common Failure Modes

- Central API host or shared service that quietly becomes a monolith.
- Cross-database joins or direct reads against another capability database.
- Broker abstractions that become MassTransit-lite without mature behavior.
- Replayable command handlers that duplicate side effects.
- Architecture docs that contradict ADRs or accepted feature plans.
- Diagrams that show a happy path but omit retry, replay-skip, DLQ, authorization failure, or idempotency paths required for acceptance.
- Technical designs that quietly make product decisions because the PRD is incomplete.
- NFRs recorded as vague hopes instead of design tradeoffs and validation gates.

## Validation Evidence

- Design or ADR links to current source and accepted feature docs.
- Technical design links to PRD-style requirements, acceptance criteria, and open questions when they remain.
- Capability ownership is explicit.
- Database, topic, queue, and route ownership are named.
- Required Mermaid sequence diagrams are present or the design records why prose is clearer.
- NFR decisions and tradeoffs are recorded with validation gates.
- Edge cases include replay, duplicate publish, failed commit, missing authorization, and partial broker failures.
- Validation commands or smokes prove the runtime path when implementation exists.

## Related Stages

- `planning`
- `design`
- `implementation`
- `code_review`
- `acceptance`
