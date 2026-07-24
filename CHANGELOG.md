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

## 2026-07-24 (repository.manifest.yaml removed)

- Type: Process
- Summary: `repository.manifest.yaml` was removed as part of this plugin's extraction into a standalone repository — it existed to mirror the FlockFlow hub's own registry pattern (a canonical-ownership index, a `quality_gates` pointer block, a `plugin` path map), none of which a standalone, product-agnostic plugin needs to carry about itself. Fixed every dependency on its existence that this removal broke: `bin/check-doc-quality-gates.py`'s repo-root detection (it walked upward looking for this exact file — now looks for `.claude-plugin/plugin.json` instead, the one marker every valid Claude Code plugin always has) and its now-dead manifest-path-validation check (removed entirely, since no `*.manifest.yaml` file exists anywhere in this plugin anymore); `AGENTS.md`/`README.md` front matter, `ai-contributor-guide.md`'s context-load order, `documentation-standard.md`'s front matter, `documentation-governance.md`'s Canonical Ownership section and one example (generalized to "the project's own registry or index, whatever form it takes" rather than one specific filename), and `quality-gates.md`'s now-dead Structure Audit and Manifest Path Validation bullets (removed) and its Acceptance Playbook link (repointed to `skills/acceptance-audit/SKILL.md`, since `skills/acceptance/playbook.md` was deleted earlier in this same day's stage.yaml retirement pass).

## 2026-07-24 (product-agnostic hooks; README rewrite)

- Type: Process
- Summary: Finished making this plugin genuinely deployable standalone, for any product. `guard-worktree-checkout.py` no longer hardcodes a primary-checkout path (or an env var named after the old repo) — it distinguishes a primary checkout from a linked worktree the same way git itself does (a linked worktree's `.git` is a file, not a directory), so it works against any repository. `push_approval.py`/`deny-unauthorized-push.py`/`approve-push.py` no longer sniff for a FlockFlow-hub-shaped workspace root (a directory holding both `AGENTS.md` and `repository.manifest.yaml`, not itself a git repo) — the approval marker now lives under this plugin's own resolved root, found the same `__file__`-relative way `steer-knowledge-search.py`'s `plugin_root()` already did, which needs nothing above whatever repo a push happens to run in. `steer-knowledge-search.py` no longer hardcodes `"product-knowledge"` as a restricted folder name — restricted paths beyond this plugin's own content are now opt-in, read from a deploying project's `.agent/workspace.map.yaml` `restricted-search-paths:` list (FlockFlow's own workspace now carries that file, preserving its existing protection explicitly instead of relying on a hardcoded default). Fixed a genuinely stale PowerShell example block in `documentation-standards/documentation-standard.md`'s Validation Checks section (referencing paths and a `.ps1` script from an even older layout, never touched through any prior restructuring) to the real `bin/*.py` invocations.
- `README.md` rewritten in the shape a real Claude Code plugin README uses (overview, philosophy, commands with usage examples, how a run works, installation, requirements, when to use) instead of an internal operating manual; the manual content it used to carry (directory index, lifecycle statuses, retired-concept history) moved into `AGENTS.md`, which is what actually serves that role.
