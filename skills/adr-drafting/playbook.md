---
id: GUIDE-PLAYBOOK-ADR-DRAFTING
title: "[GUIDE] ADR Drafting Playbook"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - stage
  - architecture
  - decisions
depends_on:
  - $root/skills/adr-drafting/stage.yaml
related:
  - $root/manifests/process.manifest.yaml
  - $root/processes/architecture-change.process.yaml
  - $root/skills/_shared/competencies/architecture.md
last_updated: 2026-07-19
---

# ADR Drafting Playbook

## Purpose

Use this playbook when the current stage is `adr_drafting`. It runs only for the `architecture_change` process — reached through the `change architecture` or `migrate` verbs — and never for `development`, `discovery`, or `knowledge_update`.

## The What

An architecture change or migration is higher blast-radius than an ordinary feature: the decision itself is often the hard part, and it needs to be recorded and approved before technical design elaborates it, not after design has already assumed an answer. `adr_drafting` sits between `planning` and `design` for this process only: `draft_adr` produces the ADR, `adr_review` decides whether it is approved.

## The Where

`adr_drafting` is not a `development`/`discovery` stage — the shared `planning.stage.yaml`'s `on_pass` default still points straight at `design.technical_design`, because that is correct for ordinary feature work. This process's own `step_scope` (in `architecture-change.process.yaml`) is what redirects the flow here instead; do not expect the mechanical transition default to do this for you, and do not skip this stage for an `architecture_change` request just because the shared default would let you.

## The How

Load `adr-drafting.stage.yaml`. Run `draft_adr` first: read `planning.md` and the promoted (draft-status) requirement register, then write the ADR into a target-local working file, `adr-draft.md`, using the same template already used by every file in `product-knowledge/decisions/` (front matter with `type: ADR`, a `## Status`, `## Date`, `## Decision`, and `## Consequences` section at minimum; add `## Alternatives Considered` when more than one real option was weighed). Give it front-matter lifecycle `status: Design` and body `## Status` reading `Proposed` — it is not yet product truth, and it has no permanent ADR number yet. If the request reached this stage through the `migrate` verb specifically (not just `change architecture`), also record a rollback plan in the ADR: the fallback path if the migration needs to be reversed after partial rollout. A pure architecture change with no data or traffic migration in flight may have nothing to roll back — do not force a rollback section where none applies, but do not skip it silently for an actual migration either.

Once the draft exists, run `adr_review`: Team Lead reads `adr-draft.md` against the same planning inputs, decides whether to approve it, and — only on approval — files its content into `product-knowledge/decisions/` under the next real `ADR-<number>-<slug>.md` name, flips its front-matter lifecycle status from `Design` to `Approved`, and its body `## Status` from `Proposed` to `Accepted`. Do not begin `design.clarify_requirements` or `design.technical_design` while the ADR is still an unapproved `adr-draft.md` working copy — this is the mandatory gate the process exists to enforce. A score below the stage minimum, or a failed review, returns to `draft_adr`, not forward.

When a process run is active, update the target README's `## Status` block along with the ADR link.

## Inputs

- `planning.md` and the promoted requirement register from the `planning` stage.
- The existing ADR template, inferred from any file under `product-knowledge/decisions/`.
- Existing ADRs and business rules the change might conflict with or supersede.

## Outputs

- `adr-draft.md`, a target-local working ADR draft (`draft_adr`), then the same content filed permanently into `product-knowledge/decisions/` as an approved, numbered ADR (`adr_review`).
- A rollback plan, when the request came in through the `migrate` verb.
- Design readiness decision and residual risks, recorded by `adr_review`.

## Not Todo List

- Do not let `design.technical_design` start while the ADR is still `Design`/`Proposed`.
- Do not treat a drafted-but-unapproved ADR as a decision anyone downstream may build on.
- Do not skip the rollback plan for a real migration, and do not invent one for a change that has nothing to roll back.
- Do not restate business rules or product facts that already live in `product-knowledge` — link to them instead.

## Related Stage

- [ADR Drafting Stage](../skills/adr-drafting/stage.yaml)

## Related Documents

- [Architecture Change Process](../processes/architecture-change.process.yaml)
- [Planning Playbook](planning.md#process-variants)
- [Design Playbook](design.md)
- [Architecture Competency](../skills/_shared/competencies/architecture.md)
- [Reasoning Competency](../skills/reasoning/reasoning.md)
