---
id: MEM-KNOWLEDGE-BASE-CHANGELOG
title: "[MEM] Knowledge Base Changelog"
type: MEM
status: Approved
owner: FlockFlow
priority: Medium
tags:
  - documentation
  - changelog
depends_on:
  - $root/README.md
related:
  - $root/README.md
last_updated: 2026-07-16
---

# Knowledge Base Changelog

## 2026-07-24 (rename)

- Type: Process
- Summary: Renamed the plugin from `ai-orchestration` to `kaizen` (`.claude-plugin/plugin.json`'s `name` field, ~22 hardcoded `ai-orchestration:<skill>` invocation prefixes across `commands/develop.md`/`discover.md`/`fix-bug.md`, and the `AGENTS.md`/`README.md` titles and opening framing). The directory on disk stays named `ai-orchestration/` for now — the maintainer is doing the GitHub-side repository rename and the move out of the FlockFlow workspace (so the intelligence layer becomes an independently installed plugin, no longer a sibling directory) separately. `AGENTS.md`/`README.md` reworded to be usable with zero assumption of a sibling workspace: no hub, no fixed relative path to any other repository. `scripts/` (the pre-port PowerShell originals) and the session's own `.agent/exec-plans/` working notes were removed by the maintainer directly; `check-adr-status.ps1`, the one script never ported to `bin/`, is gone without a Python replacement — git history preserves it if it's ever needed again.

## 2026-07-24

- Type: Process
- Summary: Retired the `stage.yaml` rulebook layer entirely — the last piece of the pre-flattening architecture. Every action and checkpoint entry in the three `commands/*.process.yaml` files now carries its own `required_inputs`/`required_outputs`/`security_checks` and (checkpoints) a `routing` table, migrated from the matching `stage.yaml` step; `process.yaml` was already the one file live-injected every run, so the second file had no remaining justification. `evidence-verification` no longer carries a hand-transcribed routing table (the actual source of a real drift: several `on_pass` pointers were authored for the old whole-stage dispatch model and no longer matched the flattened sequence order) — it now reads routing straight off the currently-injected checkpoint entry. Merged `draft_adr`, `promote_to_product_knowledge`, and `documentation_update` into one skill, `write-document` (`arguments: [doctype, mode]`), consuming `templates/` for the doctype skeleton; `adr-drafting` collapsed entirely — its review half never had a gate distinct from the plugin-wide default every checkpoint already used, so nothing bespoke survived. Renamed the `process-retrospective` persona/skill to `debrief` (the `process_retrospective` action id is unchanged). Deleted the ten now-fully-data-only stage directories (`plan`, `design`, `implementation`, `code-review`, `verification`, `acceptance`, `knowledge-maintenance`, `debugging`, `documentation`, and `adr-drafting`'s own) after confirming each playbook's content was already captured in a persona, skill, or the migrated process definitions; kept `skills/incident/playbook.md` alone as inert reference (its `stage.yaml` deleted — nothing read it — but its discipline isn't duplicated anywhere else, and incident-response is still deferred, not built). Corrected `AGENTS.md`'s false claim that top-level `templates/` was retired — it never was, and it's exactly what `write-document` depends on. Repaired several other stale references surfaced during the sweep: a `templates/README.md` link to a `standards/` path that moved a while ago, `reasoning.md`'s references to a `stages/*.stage.yaml` glob and named competency files from the pre-persona-folding era, and a handful of now-dead `Related`/`depends_on` links.

## 2026-07-23

- Type: Process
- Summary: Verb-merge pass over the action skills, using skill arguments (now that commands and skills are unified, a skill body parameterizes on `$name` placeholders declared in `arguments:` frontmatter, and the model can pass arguments when invoking). Twelve single-action skills collapsed into four merged verbs — `implement-slice` (backend/frontend implementation and minimal fixes; also fixes a real gap where `apply_minimal_fix` hard-coded the backend persona, leaving a client-side defect no correct path), `review-diff` (correctness and security-pattern passes), `review-evidence` (the four verification judgments), `record-evidence` (the three durable-recording actions). The merge axis is strictly by verb, never by domain — personas carry the domain lens. Contracts stay single-sourced: the delivery-lead quotes each action's required inputs/outputs verbatim from its rulebook `stage.yaml` entry into the dispatch prompt, and every merged skill carries a self-serve fallback map so any persona can read its own contract. Both process definitions rewired; 35 discoverable skills remain (25 action + 10 meta/support).

- Type: Process
- Summary: Finished the flattened orchestration model end to end. Rollout: `/fix-bug` flattened (four new debugging action-skills; `isolate_root_cause` becomes the third productive in-session checkpoint with the demonstrated-cause bar; the rest reuses `/develop`'s action skills; ends in a recorded outcome and process retrospective) and `/discover` flattened (a planning-prefix of `/develop` with an explicit recorded design-in-scope decision and a `/develop` continuation offer). Retirement: the ten per-stage SKILL.md wrappers, `orchestrator-conduct.md`, and `skills/_shared/competencies/` deleted (personas are canonical; `stage.yaml` files stay as the machine-readable rulebook registered in the repository manifest, playbooks stay as inert reference; `adr-drafting` stays live for the ADR gate). Conductor era closed: `manifests/`, `tooling/orchestrate/`, the `gate-orchestrate-transition`/`record-blind-rescore` hook pair and their shared library removed; the Blind Re-Score doctrine in `delivery-governance` replaced by the `evidence-verification` checkpoint practice; state records are hand-maintained in the same change set as their evidence, with the per-run journal (`.agent/runs/`) as the transition trail and the new `bin/check-develop-run.py` as the mechanical completion check. `AGENTS.md`, `README.md`, and `repository.manifest.yaml` rewritten to describe the plugin as it now is.

- Type: Process
- Summary: Flattened `/develop` from 7 per-stage mega-dispatches into 29 individually dispatched worker actions under one in-session orchestrator. Every stage step became its own skill dispatched with its own named persona; the separately dispatched team-lead gate reviewer is retired — the orchestrating session now wears the `delivery-lead` persona and performs every checkpoint itself via the new `evidence-verification` skill (a mechanical outputs-exist check plus a factual criteria read, replacing the Blind Re-Score practice for this command; independence comes from the distinct reviewer roles already in the flow). Competency content folded into all 12 agent persona files (Questions To Challenge, Review Rules, merged evidence rules — genericized, no project-literal identifiers); `team-lead.md` deleted in favor of `delivery-lead.md`; `ui-ux-developer.md` migrated into the plugin. New: a propose-only, human-gated `process-retrospective` persona and action closes every `/develop` run by reading the run journal the delivery-lead now appends to (`.agent/runs/`), proposing process improvements that only apply with explicit approval and a changelog entry. Backend and frontend implementation dispatch in parallel git worktrees when the kickoff task distribution proves them independent. The ADR gate and the other disciplines harvested from the five retired commands are wired in as stop conditions and skill rules. `/fix-bug` and `/discover` still run the per-stage model unchanged; rollout is a recorded decision checkpoint.

- Type: Process
- Summary: Cut the process-orchestrator command surface from eight commands to three — `/develop`, `/discover`, `/fix-bug` — deleting `/document`, `/verify`, `/knowledge-update`, `/architecture-change`, and `/incident-response` (command files and process definitions; git history preserves them). The five were subsets or specializations of `/develop`, and each was harvested before deletion: `/document`'s canonical-owner/link-repair/vector-refresh discipline, `/verify`'s no-scope-expansion and negative-validation rules, `/knowledge-update`'s draft-until-Solution-Architect-clears discipline and business-rule-conflict stop condition, `/architecture-change`'s ADR-approval gate (preserved as a design-flow stop condition: a system-wide decision halts technical design until an ADR is Approved), and `/discover`'s scope-decomposition stop condition are all recorded for fold-in by the in-flight `/develop` flattening plan. Incident discipline (severity triage, mitigate-before-root-cause) is deferred entirely until a production deployment exists; `skills/incident/`, `skills/documentation/`, and `skills/adr-drafting/` stay on disk with their prose updated to stop describing the retired processes as invocable. Also repaired 86 relocation-stale relative links across 17 skills files in a preceding commit.

## 2026-07-16

- Type: Tooling
- Summary: Added `tooling/orchestrate/`, a deterministic Python conductor (Phases 0-2) that executes the process/stage rulebook as code instead of leaving it to prose interpretation: `orchestrate lint` (schema + cross-reference validation — caught three real pre-existing rulebook defects on first run: two dangling `process-state-template` paths and a missing `delivery-governance` competency), `orchestrate state show/check`/`init`/`transition` (an atomic checkpointer that makes the README `## Status` block and `process-state.yaml` impossible to disagree, backed by an append-only journal), and `orchestrate run-step` (assembles a mission envelope, runs one step through a headless Claude Code session, and evaluates the result deterministically against a gate — proven with a real live pilot). Removed the rulebook machinery that existed only to compensate for having no executor: the never-instantiated stage-state concept and its template, `child_runs`, `tool_policy`/`resolution_rules`, `repository.manifest.yaml`'s per-file registry mirrors, and per-step `gate`/`transitions` YAML boilerplate (now stage-level defaults with step-level partial overrides only where genuinely needed). Authored `competencies/delivery-governance.md` as the canonical state contract. Slimmed all nine stage playbooks to judgment-only content (mechanical restatements of stage YAML removed) now that the conductor injects each stage's playbook into every node run. `AGENTS.md`'s Startup Algorithm and `README.md`'s Stage Automation Context Load Order are now conductor-first, with a one-line manual fallback for conductor-less environments.

## 2026-07-15

- Type: Process
- Summary: Added the UI/UX Developer execution role, a new visual-design competency, and two new design-stage steps (visual_design, detailed_prototypes) with a human-in-the-loop approval gate, so FlockFlow's SDLC has a defined process for producing a UI design system ahead of Milestone 10 implementation. No product design-system content was created yet.

## 2026-07-02

- Type: Implementation
- Summary: Initialization
