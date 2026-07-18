#!/usr/bin/env python3
"""SessionStart hook: nudge Claude toward init-workspace when a project has
no recorded product-knowledge location yet.

Claude Code invokes this once per fresh session (the surrounding hooks.json
entry matches only the "startup" SessionStart source, not "resume" or
"compact"). Whatever this script prints to stdout is automatically added to
Claude's context for that session; it cannot open a dialog or ask a question
itself, so it only ever prints a short informational line or nothing at all.
"""

import json
import os
import sys


def resolve_project_dir() -> str:
    """Best-effort resolution of the project directory this session started in."""
    try:
        raw = sys.stdin.read()
        if raw.strip():
            payload = json.loads(raw)
            cwd = payload.get("cwd")
            if cwd:
                return cwd
    except (json.JSONDecodeError, ValueError):
        pass

    env_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    if env_dir:
        return env_dir

    return os.getcwd()


def main() -> int:
    project_dir = resolve_project_dir()
    workspace_map = os.path.join(project_dir, ".agent", "workspace.map.yaml")

    if not os.path.isfile(workspace_map):
        print(
            "No product-knowledge location is recorded for this project yet. "
            "Run the init-workspace skill before starting product-knowledge work."
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
