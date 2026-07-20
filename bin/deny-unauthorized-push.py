#!/usr/bin/env python3
"""PreToolUse hook: unconditionally deny `git push` / `gh pr create` /
`gh pr merge` Bash calls.

Milestone 1, step 1 of the 2026-07-20 plugin-hook-enforcement-layer
ExecPlan: prove the denial mechanism itself works -- that a PreToolUse hook
can actually intercept and block a real `git push` attempt -- before any
marker-based approval logic is layered on top of it (step 2). This version
is deliberately simple: it denies every matching command, with no exception
of any kind, matched by a plain substring check on the Bash command text.

Payload shape (same contract as the existing steer-knowledge-search.py hook,
also matched on Bash): {"tool_name": "Bash", "tool_input": {"command": "..."}}.
Exiting 0 with no output allows the call through unmodified. Exiting 2 and
printing an explanation to stderr denies the call and feeds that explanation
back to Claude as actionable context.
"""

import json
import sys

GUARDED_SUBSTRINGS = ["git push", "gh pr create", "gh pr merge"]


def deny(command: str, matched: str):
    message = (
        f"Denied: this Bash command contains '{matched}', which is "
        "unconditionally blocked by this workspace's push/PR-authorization "
        "hook (Milestone 1, step 1 of the 2026-07-20 "
        "plugin-hook-enforcement-layer ExecPlan -- proving the denial "
        "mechanism itself works before any approval logic is layered on "
        "top).\n\n"
        f"Command: {command}\n\n"
        "No exceptions exist yet in this version of the hook."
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

    for substring in GUARDED_SUBSTRINGS:
        if substring in command:
            deny(command, substring)

    sys.exit(0)


if __name__ == "__main__":
    main()
