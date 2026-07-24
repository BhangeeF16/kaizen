# Contributing to kaizen

kaizen is a Claude Code plugin: commands, agent personas, skills, and hooks that run a structured, evidence-checked SDLC. Contributions of any size are welcome — a typo fix, a new skill, a hardened hook.

## Before you start

- Read [AGENTS.md](AGENTS.md) first — it's the full operating contract for this repository, including the directory layout, the orchestration model, and the standing rules every change follows.
- This plugin is product-agnostic by design: no command, skill, persona, or hook may hardcode a specific product's name, folder layout, or business logic. If your change needs to know something about the deploying project, read it from that project's own `.agent/workspace.map.yaml` (see `steer-knowledge-search.py` for the existing pattern) rather than assuming a default.
- Hooks and bundled scripts (`bin/*.py`) are Python only — no PowerShell, no shell-specific tooling. This keeps every script running the same way on any machine that has Python 3.

## Making a change

1. Fork the repository and create a branch off `main`.
2. Make your change. Keep it scoped — a bug fix doesn't need a refactor riding along with it.
3. If you touched a hook script (`bin/*.py`), smoke-test it directly: pipe a representative JSON payload into it on stdin and confirm the exit code and stderr output match what you expect (see any existing hook's own docstring for its payload shape).
4. If you retired a concept (renamed a skill, removed a file, changed a path), sweep for every reference to it before committing — `python3 bin/find-references.py --root . --terms "<old-name>" --extensions .md .yaml` should come back empty outside historical `CHANGELOG.md` entries.
5. Update `CHANGELOG.md` with a dated entry describing what changed and why.
6. Open a pull request against `main`. Describe what changed and why, not just what — the "why" is what a reviewer actually needs to evaluate the change.

## What a good contribution looks like

- **A new action skill**: one dispatchable unit of work, its own `SKILL.md` with a clear `description` (used for skill discovery), required inputs/outputs, and a Result contract matching the shape every other action skill in `skills/` already uses.
- **A new persona**: a domain lens (questions to challenge, review rules, stop conditions, required evidence) — not domain knowledge about any specific product.
- **A hook fix**: fails open on anything ambiguous or unparseable, never fails closed by mistake. Every existing hook in `hooks/hooks.json` follows this rule; a new one should too.
- **A documentation fix**: follows [`skills/documentation-standards/documentation-standard.md`](skills/documentation-standards/documentation-standard.md)'s front-matter and formatting conventions if it's a root-level Knowledge Object (`README.md`, `AGENTS.md`, `CHANGELOG.md`); skill/agent files use their own established shape instead.

## What doesn't belong here

- Anything specific to one product, company, or workspace layout. If you're building something FlockFlow-specific (or specific to whatever product you're using kaizen for), it belongs in that product's own repository, not this plugin.
- A new top-level `manifests/`, `processes/`, `stages/`, `competencies/`, or `tooling/` directory — these were deliberately retired; see `AGENTS.md`'s "Where Old Concepts Went" section for what replaced each one.

## Code of Conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). Participation means agreeing to its terms.
