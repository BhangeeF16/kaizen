---
name: documentation
description: "Use after a product or architecture change has landed and the knowledge base itself needs to catch up: updating canonical owners so a fact isn't duplicated across memory/architecture/capability docs, repairing links, updating manifests when paths or navigation changed, refreshing vector indexes after a meaningful documentation change, or recording documentation-validation evidence (front matter, metadata, and link checks) in the active plan or audit. This is the Documentation stage — the SDLC stage that produces and canonicalizes documentation as part of a feature's own lifecycle, running after Implementation/Design and before or alongside Acceptance. It is distinct from the `documentation-standards` and `governance` meta-skills this stage's own steps must follow: those two are the formatting and canonical-ownership *rules*; this skill is the *work* of applying them to a specific change's documentation footprint."
---

# Documentation

Documentation updates canonical knowledge objects, links, metadata, manifests, and generated indexes after a product or architecture change. It does not invent facts the change didn't actually produce, and it does not duplicate the same fact across memory, architecture, and capability docs — canonical ownership decides where a fact lives once, and every other mention becomes a link to that owner instead of a restatement.

A note on names, since this stage and two of the meta-skills it depends on share the word "documentation" and are easy to conflate: **this skill (`documentation`) is the SDLC stage** — the work of canonicalizing a specific change's documentation footprint, described by `stages/documentation.stage.yaml` and `playbooks/documentation.md` below. **`documentation-standards`** (a separate meta-skill, `skills/documentation-standards/SKILL.md`) is the formatting authority this stage's steps must follow — front matter, document types, lifecycle statuses, Mermaid diagrams, links, tables. **`governance`** (also separate, `skills/governance/SKILL.md`) is the canonical-ownership and acceptance-gate authority this stage's steps must follow — which document owns a fact, when a status flip to `Completed`/`Archived` is actually earned, and the Stop Conditions that block acceptance. This skill runs the stage; the other two govern how it must be run. Do not let any of the three substitute for either of the other two.

Documentation outputs — the updated knowledge objects, links, manifests, and vector indexes — live with the change being documented, not in this plugin.

The exact step sequence, roles, and per-step required inputs/outputs for this stage, and the domain competency its steps draw on, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/stages/documentation.stage.yaml"`

## Playbook (live)

The following also governs this stage, including the canonical-owner-first ordering (update owners, then links, then manifests, then vector indexes) and the Inputs/Outputs/Not-Todo-List that scope what "done" means here. It is read live from `playbooks/documentation.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/playbooks/documentation.md"`

## Bundled competency reference

All four steps in this stage run under the single `documentation_steward` role, whose sole competency per `manifests/execution-role.manifest.yaml` is `documentation`. It is bundled below as a real reference file inside this skill's own folder (`references/documentation-competency.md`) — a one-line live-injection wrapper for anyone who opens it directly from a shell — while this `SKILL.md` injects the real content directly in its own body instead, matching `/design`'s and `/acceptance`'s already-proven mechanism (Claude Code's dynamic-content substitution is single-pass, not recursive).

This competency is not the same document as the `documentation-standards` meta-skill above — `documentation.md`'s own front matter names `standards/documentation-standard.md` as something it *depends on* (required context, not its own content), and its own subject is the practice of restructuring, canonical-source decisions, metadata upkeep, cross-references, manifests, and vector refreshes, not the formatting rules themselves. Its own "Related Stages" section names both `documentation` and `acceptance_audit` directly, and its own "Required Context" links back to `playbooks/acceptance.md` — the same competency also materially informs `acceptance`'s `record_outcome` step (see `skills/acceptance/SKILL.md`, which references this file rather than re-bundling it, to avoid the same content living fully injected in two places).

### Documentation competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/documentation.md"`

## Cross-cutting meta-skill references

- **`documentation-standards`** (`skills/documentation-standards/SKILL.md`) is the most directly load-bearing meta-skill for this stage: `canonicalize_documents` and `validate_links_and_metadata` cannot be executed correctly without its Required Metadata shape, Approved Document Types, Approved Lifecycle Statuses, Mermaid diagram rules, and Link And Cross-Reference Rules. Load it explicitly, do not restate its rules from memory — this is the same relationship `/design` already established for its own diagram-producing steps.
- **`governance`** (`skills/governance/SKILL.md`) is equally load-bearing: `canonicalize_documents`'s "update canonical owners" output *is* the Business Rule And Engineering Rule Split and Stale Document Handling sequence this meta-skill's injected `documentation-governance.md` content defines, and the audits `validate_links_and_metadata` runs (structure, metadata, active old-path search, manifest path validation) are literally the Documentation Quality Gates this meta-skill's injected `quality-gates.md` content names. Before marking anything `Completed` or `Archived` as part of this stage's work, apply this meta-skill's Lifecycle Rules exactly, including the discrepancy it already records between `documentation-standard.md`'s and `documentation-governance.md`'s own approved-status lists (the union is what the mechanical `check-doc-quality-gates.py` hook enforces; see that meta-skill's own injected content for the note).
- **`reasoning`** (`skills/reasoning/SKILL.md`) underlies every step here: deciding whether a moved or renamed path is genuinely fully repaired or only partially, whether a canonical-owner conflict is material enough to raise as a required question rather than silently picking one side, and running the self-critique pass before `record_documentation_evidence` closes out the stage.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) applies when this stage runs as part of an active process with a target README `## Status` block (or `process-state.yaml`, when the conductor is installed) — this stage's own `on_pass`/`on_pass_with_risks` transitions advance to `acceptance.record_outcome`, which reads that same state, so keep it consistent as this stage's own steps run rather than leaving it stale for the next stage to discover.
- **`exec-plans-standard`** (`skills/exec-plans-standard/SKILL.md`) applies only when the document this stage is canonicalizing is itself an ExecPlan under `.agent/exec-plans/` — that document type deliberately does not carry the ordinary front-matter envelope `documentation-standards` requires elsewhere (an explicit exception both meta-skills already record), and citing it follows `documentation-standards`'s own carve-out (backticked prose naming what it is, never a Markdown link) rather than this stage's ordinary link-repair rules.
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) governs preferring a reusable script over repeated manual link/metadata checking (`Use Scripts Where You Can`), and pointing at a generated validation-output artifact instead of re-pasting it into conversation (`Durable State Pointers`) — both directly relevant to `validate_links_and_metadata` and `record_documentation_evidence`.

## Instructions

1. Run the steps in the order the stage definition states: update canonical owners first (`canonicalize_documents`), then validate links and metadata (`validate_links_and_metadata`), then refresh vector indexes when the change was meaningful (`refresh_vector_index`), then record the evidence (`record_documentation_evidence`) — do not reorder this, since later steps depend on earlier ones' outputs.
2. Execute each step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — do not skip an output because it seems redundant or the answer seems obvious.
3. Apply the `documentation-standards` meta-skill's rules to every document touched, and the `governance` meta-skill's canonical-ownership and Stop Conditions before treating any single document as finished — a document with valid front matter but a duplicate canonical owner elsewhere is not actually done.
4. Do not add plain local machine paths, do not create a shallow duplicate document when a canonical owner already exists, and do not leave stale status or evidence behind — per this stage's own playbook Not Todo List.
5. Do not finalize `canonicalize_documents` until the related canonical owners it touches have actually been reviewed, and do not skip `refresh_vector_index` for a documentation change that is genuinely meaningful, even if `validate_links_and_metadata` passed cleanly.
6. When `blocking_unknown_action` or a canonical-owner conflict calls for `ask_user_required_question` (per the `reasoning` meta-skill's materiality check), actually stop and ask — do not silently pick one side of a duplicate-owner conflict and move on.
7. If you are re-reading this skill after `stages/documentation.stage.yaml`, `playbooks/documentation.md`, or the bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
