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
  - $root/product-knowledge/business-rules/
related:
  - $root/product-knowledge/capabilities/
  - $root/ai-orchestration/README.md
last_updated: 2026-07-03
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

- [business rules](../../product-knowledge/business-rules/README.md)
- feature plans under each capability's roadmap.md
- [capabilities](../../product-knowledge/capabilities/README.md)
- [Role Profiles And Stage Sequencing](../README.md)
- relevant decisions under [decisions](../../product-knowledge/decisions/README.md)

## Source Paths To Inspect

- Feature plans under each capability's roadmap.md
- Capability docs under [capabilities](../../product-knowledge/capabilities/README.md)
- Business rules under [business-rules](../../product-knowledge/business-rules/README.md)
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

- `planning_design`
- `documentation`
- `acceptance_audit`
