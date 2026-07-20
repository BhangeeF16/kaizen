---
name: adr-drafting
description: "Use when a request reaches the `architecture_change` process (the `change architecture` or `migrate` verbs) after Planning has produced accepted, promoted requirements, and a decision needs to be drafted and approved before technical design begins: drafting an Architecture Decision Record (decision, alternatives considered, consequences, and — for a `migrate` request specifically — a rollback plan), or reviewing a drafted ADR for approval and filing it into its permanent, numbered location. This is the ADR Drafting stage — it runs only between `planning` and `design` for the `architecture_change` process, never for ordinary `development`, `discovery`, `documentation`, or `knowledge_update` work, and it does not perform the technical design itself (Design's job, once the ADR is approved)."
---

# ADR Drafting

An architecture change or migration is higher blast-radius than an ordinary feature: the decision itself is often the hard part, and it needs to be recorded and approved before technical design elaborates it, not after design has already assumed an answer. Load the stage definition, draft the decision as a target-local working copy first, and do not let technical design begin while that draft is still unapproved.

ADR Drafting outputs — the working `adr-draft.md`, and, once approved, the permanent numbered ADR filed into `product-knowledge/decisions/` — live with the feature or the decision-records folder they belong to, not in this plugin.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the domain competency its steps draw on most, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/stages/adr-drafting.stage.yaml"`

## Playbook (live)

The following also governs this stage, including exactly when it runs (only for `architecture_change`, never the shared default other processes fall through to) and the ADR template shape (front matter, `## Status`, `## Date`, `## Decision`, `## Consequences`, and when `## Alternatives Considered` applies). It is read live from `playbooks/adr-drafting.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/playbooks/adr-drafting.md"`

## Bundled competency reference

This stage's own playbook names exactly one domain competency in its Related Documents (alongside the `reasoning` meta-skill, covered below): the Architecture competency. It governs `draft_adr` directly (`solution_architect` role) and materially informs the Solution-Architect side of `adr_review` (`team_lead` reviewing a Solution-Architect artifact). It is bundled below as a real reference file inside this skill's own folder (`references/architecture-competency.md`) — a one-line live-injection wrapper for anyone who opens it directly from a shell — while this `SKILL.md` injects the real content directly in its own body instead, matching `/design`'s already-proven mechanism (Claude Code's dynamic-content substitution is single-pass, not recursive).

`solution_architect`'s full competency list per `manifests/execution-role.manifest.yaml` is `architecture`, `security`, `operations`, `performance` — but this stage's own `draft_adr` step, unlike `design.stage.yaml`'s `technical_design`, carries no `security_checks` list of its own, and `architecture.md`'s own "When To Load" list names "ADR, technical design, component diagram, deployment diagram, data-flow diagram, and sequence diagram review" directly, making it the clear primary competency here. `security.md`, `operations.md`, and `performance.md` are not bundled in full — load whichever one applies directly (`competencies/security.md`, `competencies/operations.md`, `competencies/performance.md`) only when the specific architecture decision being drafted actually turns on that concern; `security_architecture_review` in the subsequent `design` stage is where security review is mandatory, not here. `team_lead`'s own competency list (`architecture`, `testing`, `documentation`, `delivery_governance`) is covered for `adr_review` by the same bundled `architecture.md` plus the `delivery-governance` meta-skill below — `testing.md` and `documentation.md` are not primary to a decision-approval step and are not bundled here.

### Architecture competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/architecture.md"`

## Cross-cutting meta-skill references

- **`reasoning`** (`skills/reasoning/SKILL.md`) is named directly in this stage's own playbook Related Documents, and its Materiality Triggers pattern is exactly what `architecture.md`'s own "Materiality Triggers — When To Stop And Ask" section above generalizes from — an assumption that changes data ownership, system of record, or an already-depended-on API contract is always material for `draft_adr`, not something to infer past.
- **`documentation-standards`** (`skills/documentation-standards/SKILL.md`) governs the ADR as a document type directly: `ADR` is one of the Approved Document Types the front matter must use, and this stage's own required outputs are literally a lifecycle-status transition (`Design` to `Approved`) between the two steps — do not invent a status value outside that meta-skill's Approved Lifecycle Statuses list, and do not skip the front-matter envelope on either the working draft or the filed, numbered ADR.
- **`governance`** (`skills/governance/SKILL.md`) governs the canonical-ownership question `adr_review` resolves by filing the approved ADR into `product-knowledge/decisions/` under a permanent number — a decision record has exactly one canonical home once approved, and an unapproved `adr-draft.md` working copy must never be treated as a decision anyone downstream may build on, per this stage's own playbook Not Todo List. It also governs what happens when an ADR is later superseded (the `Superseded` lifecycle status this meta-skill's injected `documentation-governance.md` content defines specifically for ADRs a later decision replaced).
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) governs `adr_review` directly: this stage's own `gate_defaults` set `minimum_score: 80` and `preferred_score: 90`, the same scored-gate shape the Blind Re-Score practice applies to — a `team_lead`-role agent should independently reach the approve/reject decision from the drafted ADR and the planning inputs it must be checked against, not from the drafting agent's own self-report. It also governs the target README `## Status` block update this stage's own playbook calls for when a process run is active.

## Instructions

1. Confirm this stage actually applies before running it: it runs only for the `architecture_change` process (`change architecture` or `migrate` verbs), sitting between `planning` and `design` — do not run it, and do not expect the shared `planning.stage.yaml` `on_pass` default to route here on its own, for ordinary `development`, `discovery`, `documentation`, or `knowledge_update` work.
2. Execute `draft_adr` first: read `planning.md` and the promoted (draft-status) requirement register, then write `adr-draft.md` using the existing ADR template from `product-knowledge/decisions/`, front-matter lifecycle `status: Design`, body `## Status` reading `Proposed`. Include a rollback plan only when the request reached this stage through the `migrate` verb specifically — do not force one where nothing is actually being migrated, and do not skip one silently for a real migration.
3. Do not begin `adr_review` before `draft_adr` has produced every required output listed above, and do not begin `design.clarify_requirements` or `design.technical_design` while the ADR is still an unapproved `adr-draft.md` working copy — this is the mandatory gate this stage exists to enforce.
4. Apply the `delivery-governance` meta-skill's Blind Re-Score practice to `adr_review` before treating its decision as final, since this stage's gate is scored the same way `acceptance` and `code_review` are.
5. On approval, file the draft's content into `product-knowledge/decisions/` under the next real `ADR-<number>-<slug>.md` name, flip front-matter lifecycle status from `Design` to `Approved`, and flip body `## Status` from `Proposed` to `Accepted` — per the `documentation-standards` meta-skill's Approved Lifecycle Statuses list, not an invented status value.
6. Route `on_score_below_minimum` and `on_failure` back to `draft_adr`, never forward — a below-threshold or failed review returns to drafting, it does not advance.
7. When a Materiality Trigger from the Architecture competency above applies (data ownership, system-of-record, or an already-depended-on API contract), actually stop and ask a required question per the `reasoning` meta-skill, rather than inferring an answer and proceeding.
8. If you are re-reading this skill after `stages/adr-drafting.stage.yaml`, `playbooks/adr-drafting.md`, or the bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
