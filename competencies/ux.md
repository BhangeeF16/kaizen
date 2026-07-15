---
id: COMPETENCY-UX
title: "[COMPETENCY] UX"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - ux
depends_on:
  - $root/product-knowledge/capabilities/ui/README.md
related:
last_updated: 2026-07-03
---

# UX Competency

Use this competency for user journeys, role-specific workspaces, operational workflow clarity, navigation, empty/error states, permission-aware UX, and acceptance review of future UI experiences.

## When To Load

Load this for workflow discovery, role/persona analysis, current-user route design, operational usability review, and acceptance review of role-specific flows.

## Required Context

- relevant capability docs under [capabilities](../../product-knowledge/capabilities/README.md)
- relevant feature docs under each capability's roadmap.md
- [Authorization And Permissions](../../product-knowledge/references/api/authorization-and-permissions.md)
- [Platform roadmap](../../product-knowledge/capabilities/platform/roadmap.md) for Auth and RBAC delivery status
- [UI roadmap](../../product-knowledge/capabilities/ui/roadmap.md) for UI client design integration status
- [Source Code Context](../../product-knowledge/references/source-code-context.md)

## Source Paths To Inspect

- Current API source: `@backend/solution/src/*/Presentation/Endpoints`
- Current auth/relationship behavior: `@backend/solution/src/FlockFlow.Platform`
- No active frontend source exists yet.

## Questions To Challenge

- Which user is doing this: owner, farm admin, HR, supervisor, labor, accountant, broker, vendor, or employee?
- Is the operation self-service, admin-managed, or resource-scoped?
- What data should a user see through `/me` routes instead of broad admin `/{id}` routes?
- What happens when the feature is disabled by subscription?
- What is the least confusing recovery path when authorization or provider delivery fails?

## Common Failure Modes

- Designing one generic admin experience for every role.
- Hiding permission errors as empty data.
- Letting a user mutate state without showing the scope or target resource.
- Forgetting owner/admin users are not necessarily People employees.
- Treating contractor accountants, brokers, and vendors as employees.

## Validation Evidence

- Journey references accepted role/permission/resource-scope rules.
- Happy path, denied path, empty state, and error state are documented.
- API route and permission dependencies are named.
- Open questions are recorded before implementation.

## Related Stages

- `planning_design`
- `review`
- `acceptance_audit`
