---
id: COMPETENCY-BACKEND
title: "[COMPETENCY] Backend"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - backend
depends_on:
  - $root/AGENTS.md
related:
  - $root/README.md
last_updated: 2026-07-19
---

# Backend Competency

Use this competency for .NET capability services, Minimal API modules, CQRS/MediatR handlers, persistence, audit/outbox behavior, Kafka/RabbitMQ adapters, and backend smoke automation.

## When To Load

Load this for:

- Capability Minimal API route changes.
- Application handlers, validators, mappers, repositories, EF migrations, audit/outbox changes.
- Kafka fact/command consumers or publishers.
- RabbitMQ work, retry, DLQ, or requeue behavior.
- Docker Compose runtime acceptance for backend services.

## Required Context

- relevant feature implementation plan under each capability's roadmap.md
- backend agent rules at `@backend/AGENTS.md`
- backend active plan at `@backend/plans.md`

## Source Paths To Inspect

- `@backend/solution/src/<Capability>/Presentation/Endpoints`
- `@backend/solution/src/<Capability>/Application`
- `@backend/solution/src/<Capability>/Infrastructure`
- `@backend/solution/src/<Capability>/Domain`
- `@backend/solution/shared/FlockFlow.Platform.Hosting`
- `@backend/solution/shared/FlockFlow.Platform.Core.*`
- `@backend/solution/sdk/FlockFlow.Sdk.Kafka`
- `@backend/solution/sdk/FlockFlow.Sdk.RabbitMQ`
- `@backend/solution/tests`

## Questions To Challenge

- Does the endpoint preserve tenant/user/correlation behavior?
- Is validation in FluentValidation/application handlers rather than thin route glue?
- Does the handler write business rows, audit rows, and outbox rows atomically where required?
- Is idempotency enforced by database uniqueness, not only pre-insert checks?
- Are commands non-replayable by default?
- Is shared code still a convention package, or is capability logic leaking into it?
- When a single business action implies two or more related writes (a closure and the adjustment it causes, a status change and the record it supersedes), are they committed in one atomic transaction/outbox unit — or could a failure between them leave the two silently disagreeing?

## Common Failure Modes

- Endpoint route compiles but bypasses `BaseEndpointModule`.
- Missing authorization metadata silently derives a wrong permission key.
- Outbox publish succeeds but mark-processed fails, causing at-least-once duplicates without stable event ids.
- RabbitMQ retry hot-loops because delay/requeue topology is wrong.
- A DTO rename compiles but breaks smoke scripts or OpenAPI consumers.
- Two related domain facts that must always move together (for example, a closure event and the inventory adjustment it implies) are written as separate, independently-completable steps instead of one atomic transaction/outbox unit — a partial failure between them leaves the two silently disagreeing, and nothing detects the drift until someone notices the totals don't match. Design and review any handler that touches two related facts for this specifically; do not assume "they're both written in the same handler" already means "they're written atomically."

## Validation Evidence

- Targeted unit/integration tests for handlers, validators, outbox, and idempotency.
- Route-discovery tests for `/api/v1` routes plus `/health`, `/docs`, and `/swagger/v1/swagger.json`.
- `dotnet restore`, `dotnet build`, and `dotnet test` results when backend code changes.
- Compose smoke when runtime services or Docker settings change.
- Broker smoke for Kafka/RabbitMQ changes.
- Backend security evidence should include applicable OWASP ASVS/API review for authentication, authorization, tenant isolation, input validation, secure logging, secrets, dependency risk, and negative tests.

## Related Stages

- `implementation`
- `debugging`
- `review`
- `acceptance_audit`
