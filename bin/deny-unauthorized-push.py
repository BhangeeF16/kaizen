#!/usr/bin/env python3
"""PreToolUse hook: deny `git push` / `gh pr create` / `gh pr merge` Bash
calls by default, allowing one through only when a short-lived, single-use
approval marker exists on disk for the exact repository and branch involved.

Built for Milestone 1 of the 2026-07-20 plugin-hook-enforcement-layer
ExecPlan, closing the exact gap that let an unauthorized `git push` happen
in this workspace on 2026-07-19: prompted "don't push without asking"
instructions are advisory and can be overridden by an agent's own
multi-step reasoning. This hook makes the rule mechanical instead.

History: step 1 of this milestone was a simpler version of this same file
that denied every matching command unconditionally, with no exception of
any kind -- proving the denial mechanism itself fires and blocks a real
push before any approval logic existed. This version (step 2) layers the
marker-based approval check on top of that same proven mechanism.

Design (see the ExecPlan's Decision Log, "marker-based approval gate"):
  - By default, ANY Bash command containing `git push`, `gh pr create`, or
    `gh pr merge` is denied, regardless of which remote is named. This hook
    never special-cases any particular remote name -- that exemption exists
    only in how this milestone is validated (a scratch `test-remote`), never
    in this hook's own logic.
  - The only way through is a matching approval marker file, created ONLY by
    the separate `bin/approve-push.py` script (never by this hook). A marker
    names the exact repository and branch it approves, is consumed (deleted)
    the moment a matching push is allowed through, and expires on its own
    after a short TTL even if never consumed -- see push_approval.py.
  - This hook only ever checks for a marker's existence and consumes it. It
    never creates one. Creating a marker requires the interactive/
    orchestrating session to have already obtained the user's clear "yes"
    in chat, per this workspace's own standing safety rules (pushing code is
    "Explicit permission required," not something a hook grants on its own).

Payload shape (same contract as the existing steer-knowledge-search.py hook,
also matched on Bash): {"tool_name": "Bash", "tool_input": {"command": "..."},
"cwd": "..."}. Exiting 0 with no output allows the call through unmodified.
Exiting 2 and printing an explanation to stderr denies the call and feeds
that explanation back to Claude as actionable context.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from push_approval import (  # noqa: E402
    consume_marker,
    extract_branch_from_push_command,
    find_marker,
    find_workspace_root,
    guarded_command_kind,
    resolve_current_branch,
    resolve_repo_name,
)


def deny(reason: str, marker_path: str):
    approve_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "approve-push.py")
    message = (
        f"{reason}\n\n"
        "This workspace requires explicit, single-use approval before any "
        "`git push`, `gh pr create`, or `gh pr merge` runs -- see the "
        "2026-07-20 plugin-hook-enforcement-layer ExecPlan, Milestone 1. "
        "This hook cannot grant that approval itself. If the interactive/"
        "orchestrating session has already obtained the user's clear \"yes\" "
        "in chat for this exact push, run:\n\n"
        f'  python3 "{approve_script}" --repo <repo-name> --branch <branch-name> '
        '--note "<why this was approved>"\n\n'
        f"(expected marker location for this attempt: {marker_path})\n\n"
        "then retry the push. The marker is single-use and expires on its own "
        "shortly after creation, so it must be created immediately before the "
        "push it is meant to authorize."
    )
    print(message, file=sys.stderr)
    sys.exit(2)


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        # Malformed payload -- fail open rather than block an unrelated call.
        sys.exit(0)

    tool_name = payload.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)

    tool_input = payload.get("tool_input", {}) or {}
    command = tool_input.get("command", "")
    cwd = payload.get("cwd") or os.getcwd()

    kind = guarded_command_kind(command)
    if kind is None:
        sys.exit(0)

    workspace_root = find_workspace_root(cwd)
    if workspace_root is None:
        # Could not locate the FlockFlow workspace root at all -- fail
        # closed. A push this hook cannot reason about is not one it
        # should silently allow.
        print(
            "Could not locate the FlockFlow workspace root (a directory "
            "containing both AGENTS.md and repository.manifest.yaml) above "
            f"'{cwd}'. Denying this {kind} command rather than allowing an "
            "unauthorized push through by accident.",
            file=sys.stderr,
        )
        sys.exit(2)

    repo_name = resolve_repo_name(cwd)

    if kind == "push":
        branch_name = extract_branch_from_push_command(command, cwd) or resolve_current_branch(cwd)
    else:
        # gh pr create / gh pr merge: tied to the currently checked-out branch.
        branch_name = resolve_current_branch(cwd)

    if not branch_name:
        print(
            f"Denied: could not determine which branch this {kind} command "
            "applies to (not on a named branch, and no explicit branch "
            "argument found in the command). Cannot check for a matching "
            "approval marker without a branch name.",
            file=sys.stderr,
        )
        sys.exit(2)

    marker_path, marker = find_marker(workspace_root, repo_name, branch_name)

    if marker is None:
        deny(
            f"Denied: this Bash command runs `{kind}` for repository "
            f"'{repo_name}' branch '{branch_name}' with no approval marker "
            "present (or the marker was expired/stale/mismatched).",
            marker_path,
        )

    # A valid, matching marker exists -- consume it (single-use) and allow.
    consume_marker(marker_path)
    sys.exit(0)


if __name__ == "__main__":
    main()
