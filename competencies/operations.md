---
id: COMPETENCY-OPERATIONS
title: "[COMPETENCY] Operations"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - operations
depends_on:
  - $root/product-knowledge/architecture/deployment.md
related:
  - $root/product-knowledge/architecture/messaging.md
last_updated: 2026-07-03
---

# Operations Competency

Use this competency for Docker Compose, service startup, broker health, retry/DLQ flows, smoke scripts, operational recovery, and local runtime readiness.

## When To Load

Load this for:

- Docker Compose changes.
- Service health/docs/swagger acceptance.
- Kafka/RabbitMQ topic, queue, retry, and DLQ behavior.
- Smoke script creation or debugging.
- Operational recovery endpoint behavior.

## Required Context

- [HTTP Contract Conventions](../../product-knowledge/references/api/http-contract-conventions.md)
- [Accounting roadmap](../../product-knowledge/capabilities/accounting/roadmap.md) for salary orchestration status
- [Deployment Architecture](../../product-knowledge/architecture/deployment.md)
- [Messaging Architecture](../../product-knowledge/architecture/messaging.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)

## Source Paths To Inspect

- `@backend/docker-compose.yml`
- `@backend/scripts/smoke`
- `@backend/solution/src/*/Dockerfile`
- `@backend/solution/src/*/Program.cs`
- `@backend/solution/sdk/FlockFlow.Sdk.Kafka`
- `@backend/solution/sdk/FlockFlow.Sdk.RabbitMQ`

## Questions To Challenge

- Does the smoke call real endpoints, not only container health?
- Are topics/queues declared or auto-created in a repeatable way?
- Does retry use delayed retry behavior instead of hot-looping?
- Can DLQ messages be inspected and intentionally requeued?
- Are environment variables using container-internal ports inside Compose and host ports outside Compose?

## Common Failure Modes

- Service starts but EF migration fails on first real request.
- Kafka topic exists locally because of old state, not because compose initializes it.
- RabbitMQ retry queue TTL sends poison work into a hot loop.
- Smoke scripts mutate shared data without run-scoped ids.
- Docker image pull/build failures are hidden by insecure TLS workarounds.

## Validation Evidence

- `docker compose config`.
- `docker compose up` for affected services.
- `/health`, `/docs`, and `/swagger/v1/swagger.json` checks.
- Representative `/api/v1` route checks.
- Broker smokes such as RabbitMQ DLQ and the accountant orchestration smoke (`phase5-accountant-orchestration-smoke.ps1`).
- Runtime and dependency changes should consider [OpenSSF Scorecard](https://scorecard.dev/), [SLSA](https://slsa.dev/), [CycloneDX SBOM](https://cyclonedx.org/), and [SPDX](https://spdx.dev/) as evidence sources for repository hygiene, build integrity, dependency transparency, SBOM, and runtime exposure.

## Related Stages

- `implementation`
- `debugging`
- `knowledge_maintenance`
- `acceptance_audit`
