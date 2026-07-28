---
name: init-workspace
description: Use when a project has no recorded product-knowledge location yet and the user wants to get started, set up product knowledge, bootstrap this plugin, or begin planning/design/implementation work for the first time in this project. Also use when asked to "initialize the workspace," "set up product-knowledge," or when a SessionStart nudge reports that no product-knowledge location is recorded for this project.
---

# Init Workspace

This skill runs the one-time setup that lets every other skill in this plugin know where this project's durable product knowledge lives. It is topology-agnostic: it makes no assumption about any particular repository layout, alias set, or folder name beyond `product-knowledge` itself.

## When this skill has already run

Before doing anything else, check whether `.agent/workspace.map.yaml` exists in the current project (relative to the project root — the directory Claude Code was started in, or the nearest parent that looks like the project root if unclear). If it already exists, read it and report the recorded `product-knowledge` path back to the user in one line — do not ask the onboarding question again or recreate anything.

Then check whether `.agent/.vector/vector-sources.json` already exists. If it does, stop here. If it does not — this project was set up before local-index bootstrap existed, or the index was never built — run step 6 of the first-run flow below (build the index over the recorded `product-knowledge` path) as a one-time backfill, then report whether it was built or, if Bash was unavailable, the exact command to build it.

## First-run flow

If `.agent/workspace.map.yaml` does not exist:

1. Ask the user directly, as a required question (do not guess or default silently): "Where would you like your `product-knowledge` folder to live?" Accept a relative or absolute path. A reasonable default to offer alongside the question is `./product-knowledge`, but let the user override it.
2. Resolve the answer to an absolute path.
3. Check whether a folder already exists at that path:
   - If it already exists and already contains the six subfolders (`architecture`, `business-rules`, `capabilities`, `decisions`, `references`, `user-stories`), do not overwrite anything — this project already has real content. Just record the path in step 5.
   - If nothing exists at that path, or it exists but is missing some of the six subfolders, create the missing pieces by copying the contents of `${CLAUDE_SKILL_DIR}/templates/product-knowledge-skeleton/` into the resolved path. Each of the six subfolders in the template carries its own generic `README.md` describing what belongs there — copy those files as-is, do not paraphrase or FlockFlow-ify them.
4. Never overwrite an existing file. If a subfolder or README already exists at the destination, leave it untouched and only create what is genuinely missing.
5. Write (or create, if the directory `.agent/` does not yet exist) `.agent/workspace.map.yaml` in the project root with the resolved path, for example:

   ```yaml
   product-knowledge: /absolute/path/to/product-knowledge
   ```

6. Build the initial local search index over the resolved `product-knowledge` location, so other skills can query `bin/search-vector-db.py` instead of reading full files:
   - Create `.agent/.vector/` if it does not exist, and write `.agent/.vector/vector-sources.json` with a single source entry pointing at the resolved `product-knowledge` path:

     ```json
     {
       "sources": [
         { "root": "<resolved product-knowledge path>", "kind": "product-knowledge", "extensions": [".md", ".yaml"] }
       ]
     }
     ```

   - If Bash is available in the current session, run it from the project root:

     ```
     python3 "${CLAUDE_PLUGIN_ROOT}/bin/update-vector-db.py" --index-dir .agent/.vector/indexes --sources-config .agent/.vector/vector-sources.json
     ```

   - If Bash is not available (for example, this skill is running inside a persona without Bash tool access), do not attempt to shell out. Instead, carry the exact command above into the step-7 summary so a human or a Bash-capable session can run it, and state plainly that the index has not been built yet.
   - Never overwrite an existing `.agent/.vector/vector-sources.json` or its index — this step only runs on first-run bootstrap; a project that already has one keeps it untouched.
7. Report back a short, concrete summary: the resolved path, which of the six subfolders were newly created versus already present, whether the local search index was built (or, if Bash was unavailable, the exact command to build it), and that `.agent/workspace.map.yaml` now records this location so this question will not be asked again in this project.

## Notes

- This skill only manages the `product-knowledge` location. It does not scaffold or ask about backend/frontend source code locations — those are out of scope for this milestone's onboarding flow.
- `${CLAUDE_SKILL_DIR}` always resolves to this skill's own folder (`skills/init-workspace/`) regardless of how the plugin was installed — use that substitution literally when locating the bundled templates, never a hardcoded path.
- If the user's answer to step 1 is ambiguous or missing required information (for example, they say "somewhere sensible" with no path), ask a clarifying follow-up rather than picking a path yourself — this mirrors the plugin's broader "ask a required question rather than hide an unknown behind an assumption" convention.
