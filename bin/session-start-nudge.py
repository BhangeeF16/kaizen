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
    # .kaizen is the current location; .agent is the pre-migration legacy
    # location init-workspace's own Migration flow still recognizes and
    # offers to move -- either one means onboarding already happened.
    kaizen_map = os.path.join(project_dir, ".kaizen", "workspace.map.yaml")
    legacy_map = os.path.join(project_dir, ".agent", "workspace.map.yaml")

    if not os.path.isfile(kaizen_map) and not os.path.isfile(legacy_map):
        print(
            "No intelligence-layer or knowledge-graph location is recorded for this "
            "project yet. Run the init-workspace skill before starting delivery work."
        )

    return 0


def _selftest():
    import shutil
    import tempfile
    from contextlib import redirect_stdout
    import io

    tmp = tempfile.mkdtemp(prefix="nudge_selftest_")
    try:
        os.environ["CLAUDE_PROJECT_DIR"] = tmp

        buf = io.StringIO()
        with redirect_stdout(buf):
            main()
        assert "init-workspace" in buf.getvalue(), "expected a nudge when no workspace map exists"

        os.makedirs(os.path.join(tmp, ".kaizen"))
        open(os.path.join(tmp, ".kaizen", "workspace.map.yaml"), "w").close()
        buf = io.StringIO()
        with redirect_stdout(buf):
            main()
        assert buf.getvalue() == "", "expected no nudge once .kaizen/workspace.map.yaml exists"

        shutil.rmtree(os.path.join(tmp, ".kaizen"))
        os.makedirs(os.path.join(tmp, ".agent"))
        open(os.path.join(tmp, ".agent", "workspace.map.yaml"), "w").close()
        buf = io.StringIO()
        with redirect_stdout(buf):
            main()
        assert buf.getvalue() == "", "expected no nudge for a legacy .agent/workspace.map.yaml either"

        print("session-start-nudge.py: selftest OK")
    finally:
        os.environ.pop("CLAUDE_PROJECT_DIR", None)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        sys.exit(main())
