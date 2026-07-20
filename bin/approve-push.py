#!/usr/bin/env python3
"""Create a short-lived, single-use push/PR approval marker.

This is the ONLY thing that should ever bring a Milestone 1 approval marker
into existence (2026-07-20 plugin-hook-enforcement-layer ExecPlan). The
`deny-unauthorized-push.py` PreToolUse hook only ever checks for and
consumes a marker -- it never creates one.

This script must only be run by the interactive/orchestrating session
AFTER it has already obtained the user's clear "yes" in chat for this exact
push, per this workspace's own standing safety rule that pushing code is
"Explicit permission required," not something any script or hook grants on
its own. Running this script is itself the auditable record of that
approval having been given -- the marker's `note` field should say what was
approved and why, not just restate the branch name.

Usage:
  python3 approve-push.py --repo <repo-name> --branch <branch-name> \\
      --note "<why this was approved>" [--cwd <path>] [--approved-by <who>]

`--repo` and `--branch` default to auto-detection from the current (or
--cwd) git repository when omitted -- but pass them explicitly whenever
there is any doubt, since a mismatch here means the hook simply won't find
the marker and the push stays denied.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from push_approval import (  # noqa: E402
    MARKER_TTL_SECONDS,
    find_workspace_root,
    resolve_current_branch,
    resolve_repo_name,
    write_marker,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", help="Repository name (default: detected from origin remote / toplevel folder name)")
    parser.add_argument("--branch", help="Branch name being approved (default: current checked-out branch)")
    parser.add_argument("--note", required=True, help="Human-readable record of what was approved and why")
    parser.add_argument("--cwd", default=".", help="Repository directory to resolve repo/branch from (default: current directory)")
    parser.add_argument("--approved-by", default="interactive-session", help="Free-text note of who/what approved this (default: 'interactive-session')")
    args = parser.parse_args()

    cwd = os.path.abspath(args.cwd)

    workspace_root = find_workspace_root(cwd)
    if workspace_root is None:
        print(
            f"Could not locate the FlockFlow workspace root (a directory containing "
            f"both AGENTS.md and repository.manifest.yaml) above '{cwd}'. Refusing to "
            "create an approval marker with an undetermined location.",
            file=sys.stderr,
        )
        sys.exit(1)

    repo_name = args.repo or resolve_repo_name(cwd)
    branch_name = args.branch or resolve_current_branch(cwd)

    if not branch_name:
        print(
            "Could not determine a branch name (not on a named branch and --branch "
            "was not given). Pass --branch explicitly.",
            file=sys.stderr,
        )
        sys.exit(1)

    path = write_marker(workspace_root, repo_name, branch_name, args.note, args.approved_by)

    print(
        f"Approval marker created for repo '{repo_name}' branch '{branch_name}':\n"
        f"  {path}\n\n"
        f"This marker is single-use (consumed by the next matching push/PR command) "
        f"and expires on its own after {MARKER_TTL_SECONDS // 60} minutes if unused. "
        "Run the intended push/PR command now."
    )


if __name__ == "__main__":
    main()
