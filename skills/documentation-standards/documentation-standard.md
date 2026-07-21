---
id: STD-DOCUMENTATION-STANDARD
title: "[STD] Documentation Standard"
type: STD
status: Approved
owner: Documentation Steward
priority: High
tags:
  - documentation
  - governance
  - markdown
  - metadata
  - taxonomy
  - links
depends_on:
  - $root/AGENTS.md
  - $root/repository.manifest.yaml
related:
  - $root/standards/README.md
last_updated: 2026-07-15
---

# Documentation Standard

## Purpose

This standard defines how this knowledge base's documents are written, linked, named, typed, validated, and kept canonical.

## Retrieval Hints

Canonical answer for: documentation standard, metadata standard, document taxonomy, naming conventions, Markdown style, cross-reference rules, link rules, anchor links, reference-style links, table writing rules, Mermaid sequence diagram rules, Mermaid state diagram rules, required metadata, approved document types, and lifecycle statuses.

When an implementation plan and this document both appear in search results, use this document for the current rule and use the implementation plan only for dated migration evidence.

## Required Metadata

Every active Markdown document starts with YAML front matter:

```yaml
---
id:
title:
type:
status:
owner:
priority:
tags:
depends_on:
related:
last_updated:
---
```

`depends_on` lists required context. `related` lists useful navigation. Neither field replaces the canonical owner rules in [Knowledge Map](../README.md).

Machine-readable YAML manifests at the root of `$root/` are not Markdown Knowledge Objects and do not use this front matter envelope.

## Approved Document Types

Approved object types are:

```text
CAP, FEAT, ADR, DEC, ARCH, BR, BP, API, EVT, CMD, QRY, INT, PAGE, COMP, COMPETENCY, FLOW, SEC, NFR, TEST, AC, QST, ASM, RSK, CNS, GUIDE, STD, TEMPLATE, MAP, MEM, REF, RMAP, PLAN
```

Use one primary type per Markdown file. If a file seems to need multiple primary types, split it or choose the canonical owner and link to related objects.

`COMP` remains reserved for UI component knowledge. `COMPETENCY` is reserved for reusable work-type guidance under [Competencies](../competencies/README.md). `TEMPLATE` is reserved for reusable templates when a templates catalog exists.

## Approved Lifecycle Statuses

Allowed lifecycle statuses are:

```text
Idea, Discovery, Requirements, Design, Approved, Implementation, Completed, Deprecated, Archived
```

Use these status markers consistently when a document needs inline delivery markers:

```text
DONE -> Completed
LOCKED -> Approved
TODO -> Requirements
TBD -> Discovery
PLACEHOLDER -> Discovery
```

Do not mark a document `Completed` unless acceptance evidence exists. Do not mark a document `Archived` unless it is intentionally retained as historical context and active navigation no longer depends on it. The repository does not maintain a documentation `archive/` directory; do not introduce one without an approved plan.

## Naming Rules

- Use lowercase kebab-case filenames for normal documents.
- Use clear folder names that describe ownership, not implementation whims.
- Keep semantic IDs in YAML front matter, such as `ADR-029`, `BR-060`, `ARCH-MESSAGING`, or `PLAN-00D-MEMORY-CANONICALIZATION-GUIDE-HARDENING`.
- Use display prefixes in titles when helpful: `[ADR]`, `[BR]`, `[ARCH]`, `[GUIDE]`, `[STD]`, `[CAP]`, `[FEAT]`.
- Do not use bracketed filename prefixes such as `[ADR] foo.md`.
- Preserve historical ADR filenames as `ADR-###-slug.md`.
- Keep feature-slice codes two-digit plus letter, such as `04A`; do not use `004A`.
- Use business rules as `BR-###-slug.md`.
- Use templates as `<object>-template.md` under `ai-orchestration/templates/`.
- Do not create folders for tooling concepts that are not canonical knowledge owners.
- Do not use capability names for shared library or SDK documents.

## Markdown Writing Rules

- Use one `#` heading per file, matching the document title.
- Use short `##` sections with descriptive names.
- Prefer prose for rationale and short bullets for facts, checklists, or inventories.
- Use fenced code blocks for commands and snippets.
- Use Mermaid diagrams only when order, ownership, dependency, or failure behavior is easier to understand visually than in prose.
- Summarize and link instead of copying long ADR, business-rule, or architecture content.
- Avoid generated filler such as "This document contains..." without concrete value.
- Do not copy source code into docs when a source alias path and behavior summary are enough.
- Do not use machine-local absolute paths such as Windows drive-root paths, user-profile paths, or Unix home paths anywhere under `$root/`, including generated indexes.

## Mermaid Sequence Diagram Rules

Use Mermaid `sequenceDiagram` blocks when the reader must understand interaction order, cross-owner responsibility, async boundaries, or failure behavior. Do not add sequence diagrams for simple single-capability CRUD unless the route crosses authorization, broker, external-provider, or orchestration boundaries.

Sequence diagrams are required for:

- cross-capability workflows;
- Kafka or RabbitMQ event, command, work, retry, replay, or DLQ flows;
- orchestration workflows and state transitions;
- authentication, token refresh, authorization evaluation, or permission-precedence flows;
- external provider integrations;
- user actions that trigger multiple services, state changes, or async work.

Every required sequence diagram must show:

- the initiating actor or system;
- every capability, broker, external provider, and worker that owns a step;
- database participants only when persistence order, transaction boundary, idempotency, or audit/outbox behavior matters;
- exact event, command, topic, queue, or route names when those names are part of the contract;
- tenant, user, and correlation context when they affect correctness;
- the normal success path;
- failure, retry, replay-skip, or DLQ paths when those paths are part of the design or acceptance criteria;
- idempotency or duplicate-handling behavior when the flow can be reprocessed.

Keep sequence diagrams small. If a diagram needs more than roughly eight to ten participants, split it by logical grouping, capability, or success/failure path. Label messages with business intent and stable contract names, not class names or low-value implementation calls.

Use `alt`, `opt`, or `loop` blocks for conditional behavior. Use them sparingly; if an `alt` block needs more than a few messages, describe the detailed failure handling below the diagram and link to the canonical owner.

Example:

```mermaid
sequenceDiagram
    actor User
    participant People as People API
    participant PeopleDb as People DB
    participant Kafka as Kafka
    participant Orch as Orchestration
    participant OrchDb as Orchestration DB
    participant Accounting as Accounting API
    participant AccountingDb as Accounting DB

    User->>People: POST salary payment
    People->>PeopleDb: Save payment, audit, and Fact -> Kafka outbox
    People-->>User: 201 Created
    PeopleDb-->>Kafka: Dispatch people.salary-payment.recorded
    Kafka->>Orch: Consume fact
    Orch->>OrchDb: Store workflow state and command outbox
    Orch-->>Kafka: Publish accounting.salary-payment-posting.requested
    Kafka->>Accounting: Consume command
    Accounting->>AccountingDb: Create journal entry idempotently
```

Acceptance rule: if a feature design includes async messaging, orchestration, authorization evaluation, or external provider delivery and has no sequence diagram, the design is incomplete unless the document explicitly records why prose is clearer.

## Mermaid State Diagram Rules

Use Mermaid `stateDiagram-v2` blocks to record enforced entity lifecycles — a different diagram type from `sequenceDiagram` (which shows interaction order between participants over time) and `erDiagram` (which shows entities and their structural relationships, not behavior). A state diagram shows named states and the arrows between them that are legal transitions, which is the correct format specifically for recording which transitions a status field allows.

A `stateDiagram-v2` block is required in an `erd.md` file for any entity whose diagram shows a status-shaped field — a field whose documented values form a closed, named set (for example `Status "planned|active|closed|cancelled"`) with transition rules described elsewhere in that capability's prose (a business rule, `technical-design.md`, or equivalent). Without the diagram, the field's real constraint (which values can follow which) exists only as a reader's private reconstruction of prose scattered across two or more documents — exactly the kind of unchecked drift risk this standard exists to prevent elsewhere. A plain enum-shaped field with no documented transition rule (any value can follow any other) does not require this diagram; the requirement is specifically for fields with real, enforced sequencing.

The state diagram's transitions must match the entity's `technical-design.md` (or equivalent canonical prose) transition rules exactly — same states, same legal edges, same terminal states. If the two ever disagree, that disagreement is a real documentation defect to resolve (pick the actually-implemented behavior as correct and fix the other document), not something to paper over by omitting the diagram.

Example — `FlockBatch.Status` in `product-knowledge/capabilities/farmops/erd.md`:

```mermaid
stateDiagram-v2
    [*] --> planned
    planned --> active
    active --> closed
    active --> cancelled
    closed --> [*]
    cancelled --> [*]
```

Acceptance rule: if an `erd.md` entity has a status-shaped field with documented transition rules and no corresponding `stateDiagram-v2` block in the same file, the ERD is incomplete.

## Link And Cross-Reference Rules

- Prose references to documentation must use Markdown links.
- Repeated documentation references should use reference-style links.
- Section references should use anchors when the target section is stable.
- Plain paths are allowed only in command examples, validation scans, source-code entrypoint lists, or alias documentation.
- Use source aliases for source-root references: `@backend` for backend source, `@frontend` for frontend source, and `@product-knowledge` for the requirement knowledge base.
- Do not repeat physical source-root folder names in `$root/`; use aliases in source entrypoint lists and command examples.
- Link to the canonical owner for details and summarize only what the current document needs.
- Do not link active documents to removed top-level folders such as old `adr/`, `design/`, `execution-plans/`, `features/`, `standards/`, `maps/`, or `archive/`.
- Do not use removed summary documents as canonical references.
- Prefer one link to a canonical index plus one link to the most relevant detail document over long link lists.
- When a document moves or is deleted, update incoming links in README, AGENTS, manifests, maps, feature docs, and capability docs.
- A citation to an ephemeral or non-canonical planning artifact — a retired per-milestone tracking document from before this knowledge base's Stage 3/4 reorganization consolidated milestone-by-milestone tracking into canonical prose, or the current session's own ExecPlan under `.agent/exec-plans/` (a workspace-root, untracked planning file, not part of any repository's own tracked content) — must be written as plain, backticked prose naming what it is (for example `` `historical Milestone 5 record` `` or "this session's ExecPlan Decision Log"), never as a Markdown link. This is deliberate, not an oversight: the artifact being cited does not live inside this repository's own tracked, canonical boundary, may not exist by the time a reader looks for it, and a hard link to it would itself become exactly the kind of dangling reference this standard exists to prevent. A dangling-citation scan must not flag this pattern as an error; it must recognize the backticked `historical Milestone N record` / "this session's ExecPlan" phrasing as an intentional, resolved-by-convention citation form, and confirm only that the surrounding sentence still states the fact being cited in its own words (so the information survives even though the citation itself does not resolve).

## Table Writing Rules

Use tables when information has repeated rows with the same fields and the reader needs to scan, compare, or verify relationships.

Require tables for:

- ownership matrices;
- canonical-source maps;
- status or readiness matrices;
- API or integration catalogs;
- permission catalogs;
- glossary or index references;
- migration maps;
- validation evidence summaries.

Tables are optional for short comparison matrices and old-to-new mapping lists.

Avoid tables for:

- narrative reasoning;
- decision rationale;
- long prose;
- volatile exhaustive source-file inventories;
- content where each row needs a paragraph of explanation.

Keep cells short. If a cell needs more than one sentence, move the explanation below the table. Give every table a short lead-in sentence that explains what the reader should use it for. Use Markdown links for document references in table cells. Use monospace text for source aliases such as `@backend/solution/src/Product.ModuleName` because aliases are logical vocabulary, not native Markdown links.

If a table grows beyond roughly 20 rows, split it by section or keep only stable canonical entries. Tables support decisions; they do not replace prose recommendation and reasoning.

## Canonical Ownership Rules

Every topic has one canonical owner. The Owns/Must-Not-Own table and the knowledge-layer/reference-direction rules are owned by [Documentation Governance](../skills/governance/documentation-governance.md#ownership-boundaries); this document does not restate them.

Business rules are not engineering constraints. "No MassTransit", "no controllers", and "Kafka commands are non-replayable by default" are engineering constraints, not business rules.

| Rule Type                        | Destination                                                   |
| -------------------------------- | ------------------------------------------------------------- |
| Documentation rule               | this document                                                 |
| Delivery or test acceptance rule | [Documentation Quality Gates](../skills/governance/quality-gates.md) |

## Source-Code Alias Rules

`@backend`, `@frontend`, and `@product-knowledge` are logical aliases, not physical paths. The tracked docs define what aliases mean. A local ignored resolver may map them to one machine only.

Use source aliases in source-code entrypoint lists, source-code glossary tables, command examples, and alias documentation. Use Markdown links for documentation references.

When a command example contains a source alias, the executor must resolve the alias before running the command. Prefer stating the working directory and using relative paths for new command examples.

## Examples

Good documentation reference:

```markdown
Read the [Quality Gates](../skills/governance/quality-gates.md) before marking complete.
```

Good repeated reference:

```markdown
Use [Documentation Quality Gates][quality-gates] before acceptance.

[quality-gates]: ../skills/governance/quality-gates.md
```

Good section reference:

```markdown
See [Table Writing Rules](#table-writing-rules).
```

Good source-code entrypoint:

```markdown
Capability endpoints live under `@backend/solution/src/Product.CapabilityName/Presentation/Endpoints`.
```

Bad documentation reference:

```markdown
See `$root/README.md`.
```

Bad source-code reference:

```markdown
See a local workstation folder or drive-root path.
```

## Validation Checks

Run these checks after meaningful documentation moves:

```powershell
rg -n "\b[A-Z]:[\\/]|[Ss]ource\s+[Cc]ode\s+-\s+(BE|FE)" "$root" -g "*.md" -g "*.yaml"
rg -n "ai-orchestration/standards/(cross-reference-guide|document-taxonomy|markdown-style|metadata-standard|naming-conventions|shared-libraries-and-sdk)\\.md" "$root" -g "*.md" -g "*.yaml"
rg -n "(^|[^A-Za-z])archive[\\/]" "$root" -g "*.md" -g "*.yaml" -g "!vector/indexes/**"
powershell -ExecutionPolicy Bypass -File "$root/vector/update-vector-db.ps1"
```

Expected:

- no active local physical path references;
- no active links to deleted split standards;
- no active documentation `archive/` path references;
- vector refresh completes after meaningful documentation changes.

## Related Documents

- [Engineering Standards](README.md)
- [Documentation Governance](../skills/governance/documentation-governance.md)
- [Documentation Playbook](../skills/documentation/playbook.md)
