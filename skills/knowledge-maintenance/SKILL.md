---
name: knowledge-maintenance
description: "Use when repairing drift in this knowledge base's own structure, taxonomy, metadata, links, manifests, canonical ownership, or generated retrieval indexes — after a drift report or direct observation of a moved/renamed/deleted path, a stale manifest reference, a broken link, a near-duplicate or ownership-conflicting document pair, or a generated vector index that no longer matches the current content. This is the Knowledge Maintenance stage — it repairs the knowledge base itself, not the product it documents (it does not rewrite product knowledge without owner review, and it does not add a new taxonomy type without updating the standard). Distinct from the `documentation` stage (which canonicalizes a specific change's own docs at the point that change is made) and from ordinary editing — this stage is triggered by drift already having happened, not by new content being written."
---

# Knowledge Maintenance

Knowledge maintenance repairs drift in structure, metadata, links, manifests, retrieval indexes, canonical ownership, and stale generated context. Scan first, classify findings, update canonical owners, validate paths, then refresh generated indexes — in that order, because repairing a path before you have finished scanning for every place it is referenced just creates a second round of drift.

Maintenance changes can touch repository-level maps, manifests, guides, standards, feature indexes, capability indexes, and generated vector artifacts. Do not treat a generated index as canonical source, and do not preserve an obsolete path for nostalgia — but also do not assume every old-looking reference is dangling without checking whether it is a deliberate, already-formalized convention first (see the historical-record note under Instructions below).

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage, and the two domain competencies it draws on, are read live from this plugin's own source files every time this skill runs — there is no separate paraphrased copy of any of them anywhere, so none of it can silently drift out of date the way a hand-maintained summary could. Follow the injected content exactly, not the hand-written framing above it.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/knowledge-maintenance/stage.yaml"`

## Playbook (live)

The following also governs this stage, including the Inputs/Outputs/Not-Todo-List that scope what "done" means for `knowledge_maintenance`. It is read live from `skills/knowledge-maintenance/playbook.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/knowledge-maintenance/playbook.md"`

## Bundled competency references

Three of this stage's four steps (`detect_drift`, `repair_manifest_and_links`, `record_maintenance_evidence`) run under `documentation_steward`, whose only listed competency is `documentation`; the fourth (`refresh_generated_context`) runs under `devops_ops` (`operations, security, performance`). Both bundled competencies below self-declare `knowledge_maintenance` under their own "Related Stages" section — not a guess:

- **Documentation competency** (`documentation.md`) is the primary competency for this stage: it governs `detect_drift`, `repair_manifest_and_links`, and `record_maintenance_evidence` directly, and its own "Questions To Challenge" (does every Markdown file have valid front matter, do manifests and maps point to active paths, was vector search refreshed after meaningful changes) map almost one-to-one onto this stage's own four steps.
- **Operations competency** (`operations.md`) governs `refresh_generated_context` directly — the step responsible for this stage's `generated index validation` and `vector refresh output` required outputs.

Not bundled: `security.md` and `performance.md` are on `devops_ops`'s own competency list but are not the lens `refresh_generated_context` actually needs (index refresh, not runtime security or query performance); `architecture.md`, `testing.md`, `delivery_governance.md` (`team_lead`'s competencies) and `business_analysis.md` (`qa_engineer`'s) are not bundled because neither `team_lead` nor `qa_engineer` owns or supports any step in this stage's own sequence.

### Documentation competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/documentation.md"`

### Operations competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/_shared/competencies/operations.md"`

## Real tools for this stage (not generic advice)

This stage's own steps map onto real, already-built scripts in this plugin's `bin/` — name and use these directly rather than describing "scan for drift" abstractly:

- **`bin/search-vector-db.py --compare-all`** — the near-duplicate/ownership-conflict scanner (built for `2026-07-18-knowledge-content-integrity.md`'s Milestone 1): scores every indexed passage against every other indexed passage and reports any pair above a similarity threshold, with structural template families reported as named clusters rather than drowning the signal. Use this during `detect_drift` to surface duplicated or conflicting content, not just moved/broken paths.
- **`bin/find-references.py`** — scans for literal terms across Markdown/YAML files; use it during `detect_drift` and `repair_manifest_and_links` to confirm a moved, renamed, or deleted path genuinely has zero remaining references outside historical logs, the mechanical form of `skills/governance/quality-gates.md`'s "active old-path search" stop condition.
- **`bin/remove-matching-content.py`** — removes content matching a regex at a selectable granularity (line, section, table row, YAML key, and so on), with `--dry-run`/`--preview` support; use it for `repair_manifest_and_links` once a stale reference is confirmed, rather than a hand-edited find-and-replace.
- **`bin/update-vector-db.py`** — rebuilds the sparse TF-IDF/lexical index; this is `refresh_generated_context`'s literal `vector refresh output` required output, not a step to describe generically.
- **`bin/check-doc-quality-gates.py`** — already wired into `hooks/hooks.json` as a `PreToolUse` gate on every `Write`/`Edit`. Any front-matter, `type`/`status`, or manifest-path fix this stage makes is independently re-checked the moment it is written — a fix that would still fail the gate surfaces immediately, not only at a later audit.

## Meta-skill references

- **`reasoning`** (`skills/reasoning/SKILL.md`) — mandatory, load it alongside the domain competencies above. Use it specifically for `detect_drift`'s classification step (is a given finding genuinely material drift or a false positive — do not silently drop an ambiguous one) and for confirming a repair actually closes the gap rather than just looking closed.
- **`agent-conduct`** (`skills/agent-conduct/SKILL.md`) — "Use Scripts Where You Can" is close to this stage's entire job description: prefer the real `bin/` scripts named above over manually re-deriving the same scan by hand every time. "Narrow Grep Search" also applies directly to `detect_drift` — scope searches with specific file-type/path filters rather than scanning the entire repository broadly.
- **`governance`** (`skills/governance/SKILL.md`) — this stage is, in large part, a live execution of `skills/governance/quality-gates.md`'s "Documentation Quality Gates" and "Stop Conditions" sections (structure audit, metadata audit, active old-path search, manifest path validation, duplicate-canonical-owner detection, stale quick-load files) — load this skill for the full checklist `detect_drift` and `repair_manifest_and_links` are actually working through, not a paraphrase of it here.
- **`documentation-standards`** (`skills/documentation-standards/SKILL.md`) — load it for the actual front-matter/type/status/link rules `repair_manifest_and_links` repairs documents against. Note it governs ordinary Markdown Knowledge Objects specifically — it does not apply to `skills/`, `agents/`, `bin/`, `hooks/`, or `.agent/exec-plans/` content (the same exclusion `bin/check-doc-quality-gates.py` already applies), so do not "fix" front matter into a file this stage's own scope was never meant to touch.
- **`delivery-governance`** (`skills/delivery-governance/SKILL.md`) — this stage's state is read at entry and written at every transition the same as every other stage; load it for the state-contract mechanics behind `record_maintenance_evidence`.

## Instructions

1. Run `detect_drift` first: scan manifests, maps, and changed docs; produce a drift report and a canonical fact sync check. Use `bin/search-vector-db.py --compare-all` for near-duplicate/ownership-conflict content and `bin/find-references.py` for old-path references, not manual inspection alone.
2. Run `repair_manifest_and_links` next: update canonical owners, repair links, validate that every `$root/...`-prefixed manifest value resolves to a real file. Before treating an old-looking reference as dangling, check whether it is a deliberate, already-formalized citation convention rather than drift — `product-knowledge/AGENTS.md`'s own treatment of the `` `historical Milestone N record` `` citation pattern is the concrete precedent: what first looked like ~25 dangling citations turned out to be a deliberate, now-documented convention for content outside a repository's own tracked boundary, and only the inconsistent phrasing was a genuine defect. Do not "fix" a convention like this into a broken hard link.
3. Run `refresh_generated_context` next: refresh the vector index with `bin/update-vector-db.py` and validate the generated index. Do not report this step done on the basis of the index merely existing — confirm it reflects the content as it now stands, after the repairs above.
4. Run `record_maintenance_evidence` last: record validation output in the active plan or audit. Do not report knowledge maintenance as complete without this evidence recorded.
5. Do not rewrite product knowledge without owner review, and do not add a new taxonomy type without updating the standard first — both are explicit Not-Todo-List items for this stage.
6. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
7. If you are re-reading this skill after `skills/knowledge-maintenance/stage.yaml`, `skills/knowledge-maintenance/playbook.md`, or either bundled competency changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
