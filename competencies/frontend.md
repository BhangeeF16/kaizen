---
id: COMPETENCY-FRONTEND
title: "[COMPETENCY] Frontend"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - frontend
depends_on:
related:
  - $root/product-knowledge/capabilities/ui/README.md
last_updated: 2026-07-03
---

# Frontend Competency

Use this competency for future UI architecture, API consumption strategy, client state planning, visual implementation review, and frontend delivery planning.

## When To Load

Load this only for UI discovery, frontend architecture planning, frontend documentation, or review of future UI documents. Do not start frontend implementation without an approved Milestone 10 execution plan.

## Required Context

- [UI roadmap](../../product-knowledge/capabilities/ui/roadmap.md) for UI client design integration status
- [API references](../../product-knowledge/references/api/README.md)
- [UX Competency](ux.md)
- [Source Code Context](../../product-knowledge/references/source-code-context.md)
- relevant capability docs for the workflow being designed.
- [Authorization And Permissions](../../product-knowledge/references/api/authorization-and-permissions.md) before designing protected screens.

## Source Paths To Inspect

- No accepted frontend source tree exists yet.
- API source: `@backend/solution/src/*/Presentation/Endpoints`
- OpenAPI runtime: `/swagger/v1/swagger.json` per capability in non-production.
- Compose runtime ports in `@backend/docker-compose.yml`.

## Questions To Challenge

- Is the UI work approved, or is this still discovery?
- Does the proposed screen depend on a backend API that exists?
- Does the user role/resource-scope model support the view?
- Will a central frontend need capability-specific OpenAPI clients or a curated API client layer later?
- Is the design inventing workflows that are not accepted in feature docs?

## Milestone 10 Locked Stack

React SPA with TypeScript, shadcn/ui, Tailwind CSS, TanStack Router, React Query, Zustand, Zod. `@frontend` (`Source Code - FE/`) is currently empty; do not scaffold ahead of an approved Milestone 10 execution plan. Keep the actors listed in the business-analysis competency's "FlockFlow Actors And Personas" (owner, farm admin, HR, supervisor, labor, accountant, broker, vendor, employee) distinct in every screen — never flatten to a generic "user"/"admin".

## Common Failure Modes

- Starting UI implementation before Milestone 10 approval.
- Designing screens against imagined API fields.
- Ignoring tenant, permission, and resource-scope behavior.
- Treating admin, owner, HR, broker, vendor, accountant, and employee users as one persona.
- Building marketing pages instead of operational workflows when implementation is eventually approved.

## Validation Evidence

- UI plan links to exact API references or OpenAPI sources.
- Screens map to accepted capability workflows and permissions.
- Unknown API gaps are recorded as questions, not silently filled in.
- Milestone 10 acceptance criteria exist before implementation begins.
- Frontend security evidence should cover token handling, protected route behavior, role-aware visibility, XSS-sensitive rendering, CSP-sensitive integration decisions, API authorization assumptions, and dependency hygiene.

## Related Stages

- `planning_design`
- `documentation`
- `review`
