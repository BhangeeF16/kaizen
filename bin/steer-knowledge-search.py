#!/usr/bin/env python3
"""PreToolUse hook: steer Claude away from Grep/Glob/grep-or-find-via-Bash
and toward the local search index (bin/search-vector-db.py) when the target
of the call falls under this plugin's own knowledge content, or under any
product-specific knowledge folder the deploying project has explicitly
configured (see `read_restricted_search_paths` below).

Scope: knowledge paths only. Source-code paths (toward ast-grep / a
language server) are out of scope here.

This plugin is product-agnostic: it ships with no hardcoded knowledge of
any specific product's folder names. The only restriction always in effect
is this plugin's own content (`plugin_root()`, resolved from this file's
own location, so it's correct wherever the plugin is installed). Anything
beyond that is opt-in, per-deployment configuration -- a project that
hasn't configured `restricted-search-paths` simply gets no additional
steering, which is a safe, valid default, not a missing feature.

Claude Code invokes this once per matching PreToolUse event (see the
surrounding hooks.json entry, matcher "Grep|Glob|Bash") and passes a JSON
payload on stdin describing the pending tool call. Exiting 0 with no output
lets the call proceed unmodified. Exiting 2 and printing an explanation to
stderr denies the call and feeds that explanation back to Claude as
actionable context.

Payload shapes actually observed from a real Claude Code session (captured
2026-07-18, see this plugin's own history) — this script is written against
these, not against documentation prose alone:

  Grep: {"tool_name": "Grep", "tool_input": {"pattern": "...", "path": "product-knowledge", ...}}
  Glob: {"tool_name": "Glob", "tool_input": {"pattern": "product-knowledge/**/*.md"}}
  Bash: {"tool_name": "Bash", "tool_input": {"command": "grep -rn \"tenant\" product-knowledge", ...}}

Both `tool_input.path` (Grep) and a bare pattern with no separate `path`
(Glob, observed above) occur in practice, so both are handled.
"""

import json
import os
import re
import sys

GREP_FIND_RE = re.compile(r"\b(grep|find)\b")
GLOB_WILDCARD_RE = re.compile(r"[*?\[]")


def plugin_root() -> str:
    # This script lives at <plugin-root>/bin/steer-knowledge-search.py.
    # Resolving relative to our own file location is more reliable than
    # depending on an environment variable being propagated to us.
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_restricted_search_paths(cwd: str):
    """Best-effort read of `.agent/workspace.map.yaml`'s
    `restricted-search-paths:` list — the deploying project's own
    product-specific knowledge folders to steer Grep/Glob/grep/find away
    from, in addition to this plugin's own content (always restricted, see
    `plugin_root()`). No hard PyYAML dependency for one small list; a
    minimal indented-list reader is enough for this file's own shape.
    Returns an empty list if the file or key is absent — not configuring
    this is a valid, safe choice, not an error."""
    map_path = os.path.join(cwd, ".agent", "workspace.map.yaml")
    if not os.path.isfile(map_path):
        return []

    paths = []
    try:
        with open(map_path, "r", encoding="utf-8-sig") as f:
            in_list = False
            for raw_line in f:
                stripped = raw_line.strip()
                if stripped.startswith("restricted-search-paths:"):
                    in_list = True
                    continue
                if in_list:
                    if stripped.startswith("- "):
                        value = stripped[2:].strip().strip("'\"")
                        if value:
                            paths.append(value)
                        continue
                    in_list = False  # dedent or a new key ends the list
    except OSError:
        return []

    return paths


def normalize(path: str) -> str:
    return path.replace("\\", "/").rstrip("/").lower()


def resolve_restricted_roots(cwd: str):
    """Returns a list of normalized absolute paths that count as 'inside a
    restricted knowledge folder' for this run: this plugin's own content,
    always, plus whatever the deploying project has explicitly configured."""
    roots = [normalize(os.path.normpath(plugin_root()))]

    for configured in read_restricted_search_paths(cwd):
        abs_path = configured if os.path.isabs(configured) else os.path.join(cwd, configured)
        roots.append(normalize(os.path.normpath(abs_path)))

    return roots


def path_is_restricted(candidate: str, cwd: str, restricted_roots) -> bool:
    if not candidate:
        return False

    abs_candidate = candidate if os.path.isabs(candidate) else os.path.join(cwd, candidate)
    normalized_candidate = normalize(os.path.normpath(abs_candidate))

    for root in restricted_roots:
        if normalized_candidate == root or normalized_candidate.startswith(root + "/"):
            return True
    return False


def glob_pattern_prefix(pattern: str) -> str:
    """Extract the literal directory prefix of a glob pattern, e.g.
    'product-knowledge/**/*.md' -> 'product-knowledge'."""
    match = GLOB_WILDCARD_RE.search(pattern)
    prefix = pattern[: match.start()] if match else pattern
    return prefix.rsplit("/", 1)[0] if "/" in prefix else ""


def command_targets_restricted_path(command: str, cwd: str, restricted_roots) -> bool:
    if not GREP_FIND_RE.search(command):
        return False

    # Covers an absolute/relative path to a restricted root even when the
    # command text uses a relative or differently-cased spelling -- matching
    # on each restricted root's own folder name (dynamic: this plugin's own
    # folder name, plus whatever the deployment configured) rather than any
    # list of literal strings baked into this script.
    for root in restricted_roots:
        root_name = root.rsplit("/", 1)[-1]
        if root_name and root_name in command.lower():
            return True

    return False


def deny(reason: str):
    search_script = os.path.join(plugin_root(), "bin", "search-vector-db.py")
    update_script = os.path.join(plugin_root(), "bin", "update-vector-db.py")
    message = (
        f"{reason} Grep/Glob/grep/find are disabled here because a local search "
        "index almost always finds a better answer over this restricted content "
        "than a raw text search does.\n\n"
        f"Use the bundled search script instead:\n"
        f'  python3 "{search_script}" --query "<your terms>" --index-dir <path-to-index> [--top 8] [--kind <kind>]\n\n'
        "If no index exists yet for this project, build one first:\n"
        f'  python3 "{update_script}" --index-dir <path-to-index> --sources-config <path-to-sources-config>\n\n'
        "(A project following this workspace's own convention keeps its index "
        "under .agent/.vector/indexes/ and its sources config alongside it.)"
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
    tool_input = payload.get("tool_input", {}) or {}
    cwd = payload.get("cwd") or os.getcwd()

    restricted_roots = resolve_restricted_roots(cwd)

    if tool_name == "Grep":
        target = tool_input.get("path") or "."
        if path_is_restricted(target, cwd, restricted_roots):
            deny(f"Grep targeting '{target}' is redirected.")
        sys.exit(0)

    if tool_name == "Glob":
        target = tool_input.get("path")
        if not target:
            target = glob_pattern_prefix(tool_input.get("pattern", ""))
        if target and path_is_restricted(target, cwd, restricted_roots):
            deny(f"Glob targeting '{target}' is redirected.")
        sys.exit(0)

    if tool_name == "Bash":
        command = tool_input.get("command", "")
        if command_targets_restricted_path(command, cwd, restricted_roots):
            deny("This Bash command runs grep/find over restricted knowledge content and is redirected.")
        sys.exit(0)

    # Any other tool this hook happens to be invoked for: never interfere.
    sys.exit(0)


if __name__ == "__main__":
    main()
