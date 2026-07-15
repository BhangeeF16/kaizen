---
id: COMPETENCY-SECURITY
title: "[COMPETENCY] Security"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - security
depends_on:
  - $root/product-knowledge/architecture/authentication.md
related:
last_updated: 2026-07-03
---

# Security Competency

Use this competency for authentication, authorization, tenant isolation, secret handling, recovery/admin endpoints, partner access, provider integration risk, and permission design.

## When To Load

Load this for:

- JWT/authentication changes.
- Permission, role, override, feature-gate, or resource-scope changes.
- Platform authorization evaluator changes.
- Secret handling, provider integration, or identity-provider configuration.
- Recovery, admin, or operational endpoint exposure.

## Required Context

- [Authorization And Permissions](../../product-knowledge/references/api/authorization-and-permissions.md)
- [Platform roadmap](../../product-knowledge/capabilities/platform/roadmap.md) for Auth and RBAC delivery status
- [Authentication Architecture](../../product-knowledge/architecture/authentication.md)
- [Integration Readiness](../../product-knowledge/references/integrations/integration-readiness.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)
- relevant capability docs for protected resources.

## Source Paths To Inspect

- `@backend/solution/src/FlockFlow.Platform`
- `@backend/solution/shared/FlockFlow.Platform.Hosting/Security`
- `@backend/solution/shared/FlockFlow.Platform.Hosting/Http/MinimalApi/BaseEndpointModule.cs`
- capability endpoint modules under `@backend/solution/src/*/Presentation/Endpoints`
- `@backend/docker-compose.yml`

## Questions To Challenge

- Is a request authenticated in every environment, including Development/local?
- Does the endpoint fail closed if Platform authorization is unavailable?
- Are user permission overrides evaluated before role permissions?
- Are feature/subscription gates hard denies?
- Is the resource scope explicit enough for farm/house/batch-specific access?
- Are secrets stored as references instead of plaintext values?

The authorization precedence order and permission vocabulary are product facts, not agent instructions — they are owned by [Authentication And Authorization](../../product-knowledge/architecture/authentication.md). Read it before answering the questions below; this competency does not restate it.

## Common Failure Modes

- Reintroducing development header shortcuts that bypass JWTs.
- Treating self-service `/me` routes as anonymous routes.
- Broad role assignment that ignores tenant or resource scope.
- Provider integration secrets leaking into docs, config, migrations, or logs.
- Authorization metadata missing on sensitive routes and relying on a bad derived permission key.

## Standards And Evidence

Use these standards as evaluation inputs, not as mandatory full compliance programs for every small change:

- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) for application security control review.
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/) for API authorization, object access, and abuse-case review.
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) for implementation-level secure coding references.
- [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) for secure development lifecycle checks.

Required evidence depends on the changed surface. Auth, tenant isolation, permissions, secrets, external providers, and protected API changes must record security evidence before acceptance.

## Validation Evidence

- Authenticated and unauthorized request tests.
- Permission decision tests for user override, role permission, feature hard deny, and default deny.
- Route scan for `AllowAnonymous`, `SkipFlockFlowPermission`, and `RequireFlockFlowPermission`.
- Smoke or integration proof that capability services call Platform authorization evaluator.

## Related Stages

- `planning_design`
- `implementation`
- `review`
- `acceptance_audit`
