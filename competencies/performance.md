---
id: COMPETENCY-PERFORMANCE
title: "[COMPETENCY] Performance"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - performance
depends_on:
  - $root/product-knowledge/architecture/services.md
related:
  - $root/product-knowledge/architecture/messaging.md
last_updated: 2026-07-03
---

# Performance Competency

Use this competency for query shape, indexes, async processing, broker throughput, retry behavior, API latency, and runtime bottlenecks.

## When To Load

Load this for:

- List/report endpoints, query plans, or index design.
- Outbox dispatcher, Kafka consumer, RabbitMQ worker, retry, or DLQ throughput changes.
- Cross-capability smoke slowdowns or container startup issues.
- Performance-sensitive reporting/export features.

## Required Context

- relevant capability docs.
- [Services Architecture](../../product-knowledge/architecture/services.md)
- [Messaging Architecture](../../product-knowledge/architecture/messaging.md)
- [HTTP Contract Conventions](../../product-knowledge/references/api/http-contract-conventions.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)
- active feature performance or acceptance criteria.

## Source Paths To Inspect

- EF configurations and migrations under `@backend/solution/src/*/Infrastructure`
- query handlers under `@backend/solution/src/*/Application`
- outbox and broker code under `@backend/solution/shared` and `@backend/solution/sdk`
- smoke scripts under `@backend/scripts/smoke`

## Questions To Challenge

- Is the query tenant-first and bounded?
- Are list endpoints paged where result sets can grow?
- Does a report/export need asynchronous handling later?
- Can retry behavior amplify load during failures?
- Does idempotency rely on an indexed unique key?
- Are consumers committing offsets only after durable state is saved?

## Common Failure Modes

- Tenant filters applied after loading too much data.
- Missing indexes on tenant id, source event id, status, or processed timestamps.
- Infinite or immediate broker retries causing load spikes.
- Synchronous provider delivery blocking API requests.
- Report/export endpoints building unbounded in-memory datasets.

## Validation Evidence

- Migration/index review for new query paths.
- Targeted integration test or smoke with realistic list/report shape.
- Broker retry/DLQ smoke for failure load.
- Logs or metrics showing dispatcher/consumer behavior under duplicate/retry conditions.

## Related Stages

- `planning_design`
- `implementation`
- `debugging`
- `review`
