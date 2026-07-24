---
name: write-document
description: "Use whenever a delivery run needs a Knowledge Object created from its template or an existing one updated to reflect changed behavior: drafting an ADR, filing a resolved requirement-register row into its canonical destination (business rule, capability, decision, user story, architecture), or updating the docs an implementation slice touched. This is the promote_to_product_knowledge action of the planning stretch, the documentation_update action of the implementation stretch, and the ADR-drafting half of technical_design's stop condition — one Agent-tool dispatch each, parameterized by doctype and mode, distinct from the later review-evidence documentation_evidence_review pass that judges this work, not produces it."
arguments: [doctype, mode]
---

# Write Document

Produce or update exactly one properly-shaped Knowledge Object. `mode: create` starts from the matching template in `templates/`; `mode: update` edits an existing canonical document in place. Both apply the same formatting law from `documentation-standards` — front matter, lifecycle status, link/table/diagram rules — regardless of which doctype is in play; that meta-skill is cited here, not restated.

## Dispatch

One synchronous `Agent`-tool call. `subagent_type` is whatever role the dispatching action entry names (`business-analyst` for `promote_to_product_knowledge`, `documentation-steward` for `documentation_update`, `solution-architect` for the ADR half of `technical_design`) — this skill defines the contract, not the persona.

## `doctype` values and their template

Match `doctype` to its skeleton in `templates/`: `adr` → `adr-template.md` (also covers a non-architectural `DEC`), `business-rule` → `business-rule-template.md`, `capability` → `capability-template.md`, `feature` → `feature-template.md`, `user-flow` → `user-flow-template.md`, `api` → `api-template.md`, `integration` → `integration-template.md`, `event` → `event-template.md`, `command` → `command-template.md`, `query` → `query-template.md`, `question` → `question-template.md`, `roadmap` → `roadmap-template.md`, `test-strategy` → `test-strategy-template.md`, `ui-component` → `ui-component-template.md`, `ui-page` → `ui-page-template.md`, `acceptance-criteria` → `acceptance-criteria-template.md`, `implementation-plan` → `implementation-plan-template.md`. A resolved requirement-register row whose canonical destination doesn't match one of these (there is no dedicated user-story or architecture template today) uses the generic Purpose/Scope/Canonical Content/Relationships/Validation shell `templates/README.md` describes, and the gap is worth flagging rather than silently working around it if it recurs.

## Required inputs

- `mode: create` — the structured data to fill the template (a resolved requirement-register row, or `planning.md` plus the promoted requirement register for an ADR) and, for an ADR specifically, whether the request reached this point via the `migrate` verb (adds a mandatory rollback plan).
- `mode: update` — the changed behavior an implementation slice actually produced, and the existing document(s) it affects.

## Required outputs (all mandatory)

- `mode: create` — a new or updated file at the destination canonical folder, with real front matter (`id`, `title`, `type`, `status`, `owner`, `priority`, `tags`, `depends_on`, `related`, `last_updated`), lifecycle status `Requirements` (draft) for an ordinary promoted row, or `Design` (body `## Status: Proposed`) for a freshly drafted ADR — never `Approved`/`Accepted` straight out of this dispatch; the destination folder's README index updated to list it; for a promoted row, the requirement-register row marked promoted with a link to the filed document.
- `mode: update` — the canonical owner for each changed fact updated in place, any manifest pointing at a changed path updated, a search/vector index refresh when meaningful docs changed.

## Rules

- If a fact's or row's canonical destination cannot be determined, stop and ask — never invent a new owner or duplicate the fact across two documents.
- `mode: update`: when the change moved or deleted a path, every active reference to it is repaired — not just noted — before this action reports pass. When the index genuinely cannot be refreshed (tooling unavailable, not merely "not run yet"), stop and record exactly why.
- `mode: create` for an ADR: this dispatch produces only the working draft (`adr-draft.md`, target-local, `Design`/`Proposed`). Filing it into `product-knowledge/decisions/` under a permanent number with status flipped to `Approved`/`Accepted` happens only after the evidence-verification checkpoint pass that follows this dispatch approves it — never inside this same dispatch.
- Never invent a lifecycle status outside `documentation-standards`' Approved Lifecycle Statuses list.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
