---
id: COMPETENCY-TESTING
title: "[COMPETENCY] Testing"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - testing
depends_on:
  - $root/ai-orchestration/governance/quality-gates.md
related:
  - $root/ai-orchestration/manifests/stage.manifest.yaml
last_updated: 2026-07-03
---

# Testing Competency

Use this competency when proving behavior, writing tests, debugging failures, or deciding whether a change is accepted.

## When To Load

Load this for:

- New or changed backend behavior.
- Refactors that affect routes, persistence, messaging, authorization, or documentation validation.
- Debugging failed tests or smoke scripts.
- Acceptance review before continuing to further work.

## Required Context

- relevant implementation plan under each capability's roadmap.md
- [Quality Gates](../governance/quality-gates.md)
- [Acceptance Playbook](../playbooks/acceptance.md)
- relevant API reference under [API references](../../product-knowledge/references/api/README.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)
- backend `@backend/plans.md` when code changes are involved.

## Source Paths To Inspect

- `@backend/solution/tests`
- `@backend/scripts/smoke`
- `@backend/solution/src/<Capability>`
- `@backend/docker-compose.yml`
- [vector](../../vector/README.md)

## Questions To Challenge

- Is this a unit invariant, integration contract, or runtime acceptance question?
- Does the test prove behavior or only implementation shape?
- Is idempotency verified at the database/contract boundary?
- Does the smoke call real endpoints or only `/health`?
- Are failed-path behaviors covered, such as forbidden access, poison work, duplicate messages, and invalid payloads?

## FlockFlow Test And Smoke Surface

- `dotnet test "FlockFlow.slnx" --no-build -m:1 -v minimal` (or `--filter "FullyQualifiedName~..."` for a targeted slice).
- `@backend/solution/tests/FlockFlow.UnitTests` and `@backend/solution/tests/FlockFlow.IntegrationTests` (PostgreSQL/Testcontainers — requires Docker or an external connection string; don't claim these passed without it actually available).
- Named smoke scripts: `phase2-all-services-compose-smoke.ps1`, `phase2-rabbitmq-dlq-smoke.ps1` (needs `-AllowQueuePurge`, local queues only), `phase3-platform-acceptance-smoke.ps1`, `accountant-paid-pilot-smoke.ps1`, `phase5-accountant-orchestration-smoke.ps1`.

## Cross-Capability And Idempotency Edge Cases

- Kafka redelivery: verify consumers are idempotent by tenant + event id + event type + consumer identity, not just on the happy path.
- RabbitMQ retry/DLQ: verify delayed retry (not a hot loop) and that DLQ messages can be inspected and intentionally requeued.
- Tenant isolation: verify a second tenant/user cannot read or mutate another tenant's data.
- Authorization precedence: hard deny, user explicit deny, user explicit allow, role allow, default deny — test each rung, not just the allow case.

## Common Failure Modes

- Running broad tests without a targeted assertion for the changed behavior.
- Claiming compose success without calling real API routes.
- Testing retry policy in memory but not validating DLQ behavior in RabbitMQ.
- Missing route-discovery tests after Minimal API changes.
- Letting smoke scripts depend on non-repeatable static tenant data.

## Validation Evidence

- Unit tests for pure invariants and validators.
- Integration tests for persistence, audit/outbox, authorization, and messaging contracts.
- Smoke scripts for Docker Compose, broker flow, DLQ, and cross-capability workflows.
- Terminal output from restore/build/test or explicit note explaining why it was not run.
- Security-sensitive work needs security evidence through negative tests or smoke evidence for unauthorized access, forbidden access, cross-tenant access, invalid input, duplicate/replay behavior, and missing permission metadata where applicable.

## Related Stages

- `implementation`
- `debugging`
- `review`
- `acceptance_audit`
