---
id: COMPETENCY-BUSINESS-ANALYSIS
title: "[COMPETENCY] Business Analysis"
type: COMPETENCY
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - competencies
  - business-analysis
depends_on:
  - $root/AGENTS.md
related:
  - $root/README.md
last_updated: 2026-07-18
---

# Business Analysis Competency

Use this competency for PRD-style module requirements, functional requirements, business rules, workflow scope, acceptance criteria, MVP boundaries, and product tradeoffs.

## When To Load

Load this for:

- Requirements discovery.
- PRD-style module definition before technical design.
- Functional requirement gathering and review.
- Business-level nonfunctional expectation gathering.
- Business-process review.
- Business-rule clarification.
- Milestone slicing and MVP/pilot scope.
- Cross-capability workflows such as accountant paid-pilot flow.
- Acceptance criteria and readiness review.

## Required Context

- feature plans under each capability's roadmap.md
- [Role Profiles And Stage Sequencing](../../../README.md#6-role-profiles-and-stage-sequencing)

## Source Paths To Inspect

- Feature plans under each capability's roadmap.md
- Backend source only when validating implemented behavior.

## Questions To Challenge

- Is this a confirmed requirement, an inference, or a recommendation?
- What problem is the module solving, for which actor, and what outcome proves it worked?
- What are the functional requirements, and which ones are explicitly out of scope?
- Which business-level nonfunctional expectations matter, such as auditability, reporting freshness, usability, availability expectation, or operational recovery?
- Which capability owns this business rule?
- Is this needed for the paid pilot, or is it future scope?
- Does the workflow require orchestration now, or can it remain manual/explicit?
- Are permissions and tenant/resource ownership clear for the user who performs the action?
- Are acceptance criteria testable, or are they only aspirations?

## PRD Output Rules

When acting as Business Analyst for a module or feature, produce or validate a PRD-style requirements section before technical design is accepted.

The PRD-style output should include:

- problem statement and business outcome;
- actors, roles, and resource scopes;
- functional requirements;
- business-process flow;
- business rules and policy decisions;
- business-level nonfunctional expectations;
- acceptance criteria;
- assumptions, open questions, and explicit out-of-scope items.

Do not decide database schema, broker topology, hosting model, or implementation order in the PRD. Link to architecture when technical design is needed.

## Functional And Nonfunctional Split

Business Analysis owns functional requirement clarity and business-level NFR discovery. Solution Architecture owns technical NFR tradeoffs and design decisions. QA owns testability and evidence.

If a nonfunctional expectation affects architecture, security, performance, operations, or testing, record it as a requirement and hand it to the matching competency instead of solving it inside the PRD.

## Materiality Triggers — When To Stop And Ask

Generalizes the same non-negotiable human-approval pattern `skills/design/stage.yaml`'s `visual_design` step uses for the UI design system (a human must explicitly approve before work proceeds, no self-certified pass allowed — see [Architecture Competency](architecture.md#materiality-triggers--when-to-stop-and-ask) for the Solution Architect equivalent). The following assumptions are always material for Business Analyst work: when a requirement decision matches one of them, stop and raise a required question (see [Reasoning](../../reasoning/reasoning.md)) rather than inferring an answer and proceeding.

- An assumption about who a business rule's actor is, when the request does not name one.
- An assumption that a requirement is in scope for the current feature, when the request does not say whether it is current or future scope.
- An assumption that resolves a conflict between two existing business rules, instead of surfacing the conflict as an open question.

Each of these is checkable against the requirement in hand: either the decision matches one of the three, in which case a required question is mandatory, or it does not, in which case ordinary inference is fine.

## Common Failure Modes

- Promoting a brainstorm into a canonical rule without decision evidence.
- Treating a technical design assumption as a confirmed business requirement.
- Calling a vague feature idea a PRD without actors, workflow, acceptance criteria, or open questions.
- Mixing accounting, HR, farm operations, partners, and inventory ownership.
- Designing automatic accounting behavior without valuation inputs.
- Treating contractors, vendors, brokers, employees, owners, and admins as the same actor.
- Accepting a workflow without failure/recovery states.

## Validation Evidence

- Requirement links to a canonical business rule or explicit open question.
- PRD-style requirements separate functional requirements, business rules, business-level NFR expectations, assumptions, and out-of-scope items.
- Acceptance criteria name the actor, capability, data change, and failure path.
- Scope says what is explicitly out of scope.
- Implemented behavior is checked against source, tests, or smoke output.

## Related Stages

- `planning`
- `design`
- `documentation`
- `acceptance`
