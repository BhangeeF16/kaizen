#!/usr/bin/env python3
"""PreToolUse hook: prevent two concurrent Claude Code sessions from
colliding on `git checkout` / `git switch` inside a shared primary checkout.

## Why this exists

2026-07-19: two background agents were both told to work directly in the same
shared primary checkout. Running concurrently rather than sequentially, one
agent's `git checkout` of its own branch landed while the other's uncommitted
work sat in the same working directory -- stranding real work on the wrong
branch until a human caught it by hand.

Worktrees are the actual fix; this hook is the backstop for when a session
works in a shared primary checkout anyway, which is how the incident happened.

## What it does

Matches a `Bash` call containing a `git checkout`/`git switch` that would
change the checked-out branch (not a file-restore form like `git checkout --
path`), whose effective working directory is a *primary* checkout. Linked
worktrees are skipped -- they are exactly the isolation that makes this
collision impossible. Primary vs linked is told apart the way git itself
does: a linked worktree's `.git` is a file, a primary checkout's is a
directory. No repository path is hardcoded.

A claim marker (`<checkout>/.git/claude-agent-claim.json`) records which
branch the shared checkout is claimed for and when. A live (non-stale) claim
naming a *different* branch denies the checkout; otherwise it is allowed and
the marker is refreshed.

Fails open (exit 0) whenever it cannot confidently determine both a primary
checkout and a concrete target branch -- occasionally missing a real collision
beats blocking legitimate work.
"""

import json
import os
import re
import shlex
import subprocess
import sys
from datetime import datetime, timezone

CLAIM_MARKER_RELATIVE_PATH = os.path.join(".git", "claude-agent-claim.json")
DEFAULT_STALE_MINUTES = 30

# Args stop at the shell separator, so each invocation in a chain is matched
# separately -- a greedy `(.*)` swallowed every later one.
GIT_CHECKOUT_SWITCH_RE = re.compile(r"\bgit\s+(checkout|switch)\b([^&|;\n]*)")
SEGMENT_SPLIT_RE = re.compile(r"&&|\|\||\||;|\n")
CD_RE = re.compile(r"^\s*cd\s+(.+?)\s*$")


def stale_minutes() -> float:
    raw = os.environ.get("WORKTREE_GUARD_STALE_MINUTES")
    if not raw:
        return DEFAULT_STALE_MINUTES
    try:
        return float(raw)
    except ValueError:
        return DEFAULT_STALE_MINUTES


def to_native_path(path: str) -> str:
    """Convert a Git-Bash-style absolute path ('/d/proj/...') to native
    Windows form. Filesystem calls must use this form: a native Windows
    interpreter does not understand Git Bash's drive-letter mount convention
    and silently resolves '/d/proj' against the current drive's root instead.
    No-op for paths already native or relative."""
    if not path:
        return path
    m = re.match(r"^/([A-Za-z])/(.*)$", path.replace("\\", "/"))
    return f"{m.group(1).upper()}:\\" + m.group(2).replace("/", "\\") if m else path


def resolve_effective_dir(command: str, session_cwd: str, match_start: int) -> str:
    """Walk the command's `&&`/`;`/`|`-separated segments in order, tracking
    the working directory implied by any `cd <path>`, up to the segment
    containing `match_start`. A heuristic, not a shell parser -- good enough
    for the `cd <path> && git checkout <branch>` shape the incident used, and
    for the common case of no `cd` at all."""
    current_dir = session_cwd or os.getcwd()
    pos = 0
    for sep in list(SEGMENT_SPLIT_RE.finditer(command)) + [None]:
        seg_end = sep.start() if sep else len(command)

        cd_match = CD_RE.match(command[pos:seg_end].strip())
        if cd_match:
            target = cd_match.group(1).strip().strip('"').strip("'")
            if target and not os.path.isabs(target) and not re.match(r"^[A-Za-z]:", target) and not target.startswith("/"):
                target = os.path.join(current_dir, target)
            current_dir = target

        if pos <= match_start < seg_end:
            return to_native_path(current_dir)
        if sep is None:
            break
        pos = sep.end()

    return to_native_path(current_dir)


def resolve_previous_branch(effective_dir: str):
    """Best-effort target of `git checkout -` / `git switch -`. None on any
    failure -- callers treat that as "no determinable branch" and fail open."""
    try:
        result = subprocess.run(
            ["git", "-C", effective_dir, "rev-parse", "--abbrev-ref", "@{-1}"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            branch = result.stdout.strip()
            if branch and branch != "@{-1}":
                return branch
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def extract_target_branch(subcommand: str, args_text: str, effective_dir: str):
    """Branch a single `git checkout`/`git switch` invocation would leave the
    repo on, or None if it is not a branch switch.

    Accepted limitation: a heuristic over command text, not a real argument
    parser. Written to positively recognize the common shapes (`<branch>`,
    `-b <new>`, `-c <new>`, `-`) and fail open (None) on anything ambiguous,
    rather than risk blocking a legitimate file restore."""
    text = args_text.strip()
    if not text:
        return None

    try:
        tokens = shlex.split(text, posix=True)
    except ValueError:
        return None  # unbalanced quotes -- can't parse, fail open

    if "--" in tokens:
        return None  # `git checkout <ref> -- <paths>` restores files

    create_flags = {"-b", "-B"} if subcommand == "checkout" else {"-c", "-C"}

    i = 0
    new_branch = None
    first_positional = None
    while i < len(tokens):
        tok = tokens[i]
        if tok in create_flags:
            if i + 1 >= len(tokens):
                return None
            new_branch = tokens[i + 1]
            i += 2
            continue
        if tok in ("--detach", "-d"):
            return None  # detached HEAD: no branch identity to claim
        if not tok.startswith("-") and first_positional is None:
            first_positional = tok
        i += 1

    if new_branch:
        return new_branch
    if first_positional is None:
        return None
    if first_positional == "-":
        return resolve_previous_branch(effective_dir)
    if first_positional == ".":
        return None  # discards local changes, no branch switch
    if subcommand == "checkout" and "/" in first_positional and "." in os.path.basename(first_positional):
        return None  # dotted extension: looks like a path, ambiguous -- fail open
    return first_positional


def find_invocations(command: str):
    """(subcommand, args_text, match_start) per `git checkout`/`git switch`
    found, each args_text bounded to its own shell segment by the regex."""
    for m in GIT_CHECKOUT_SWITCH_RE.finditer(command):
        yield m.group(1), m.group(2), m.start()


def read_claim(marker_path: str):
    try:
        with open(marker_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError, ValueError):
        return None


def claim_age_minutes(claim: dict):
    ts = claim.get("claimed_at")
    if not ts:
        return None
    try:
        parsed = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - parsed).total_seconds() / 60.0


def write_claim(marker_path: str, branch: str, session_id: str):
    payload = {
        "claimed_branch": branch,
        "claimed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "claimed_by": session_id or f"pid:{os.getpid()}",
        "note": (
            "Recorded automatically by guard-worktree-checkout.py on a git "
            "checkout/switch inside a shared primary checkout. Safe to delete "
            "by hand if stale."
        ),
    }
    os.makedirs(os.path.dirname(marker_path), exist_ok=True)
    tmp_path = marker_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    os.replace(tmp_path, marker_path)


def deny(target_branch: str, claim: dict, age_minutes: float, effective_dir: str, threshold: float):
    marker_path = os.path.join(effective_dir, CLAIM_MARKER_RELATIVE_PATH)
    print(
        f"Denied: the shared primary checkout at '{effective_dir}' is currently claimed "
        f"by branch '{claim.get('claimed_branch')}' "
        f"(claimed {age_minutes:.1f} minute(s) ago by {claim.get('claimed_by', 'another session')}, "
        f"still within the {threshold:g}-minute staleness window).\n\n"
        f"Checking out '{target_branch}' here would risk stranding that session's "
        "uncommitted work on the wrong branch -- this is the exact 2026-07-19 incident "
        "this guard exists to prevent (two concurrent sessions sharing one working "
        "directory, one's checkout landing while the other's uncommitted work was still "
        "sitting there).\n\n"
        "Use a dedicated worktree instead so both sessions can work concurrently without "
        "colliding:\n"
        f"  git worktree add <path-for-new-worktree> {target_branch}\n\n"
        "If the other session has actually ended and this claim is just stale:\n"
        f"  - wait for it to age past the {threshold:g}-minute staleness window, or\n"
        f"  - delete the marker by hand: {marker_path}",
        file=sys.stderr,
    )
    sys.exit(2)


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        sys.exit(0)  # malformed payload -- fail open

    if payload.get("tool_name") != "Bash":
        sys.exit(0)

    tool_input = payload.get("tool_input", {}) or {}
    command = tool_input.get("command", "") or ""
    session_cwd = payload.get("cwd") or os.getcwd()
    session_id = payload.get("session_id")

    threshold = stale_minutes()

    for subcommand, args_text, match_start in find_invocations(command):
        effective_dir = resolve_effective_dir(command, session_cwd, match_start)

        # A linked worktree's `.git` is a file, not a directory -- out of
        # scope, it is already isolated. Same for "not a repo at all".
        if not os.path.isdir(os.path.join(effective_dir, ".git")):
            continue

        target_branch = extract_target_branch(subcommand, args_text, effective_dir)
        if not target_branch:
            continue  # file-restore / ambiguous / no-op form

        marker_path = os.path.join(effective_dir, CLAIM_MARKER_RELATIVE_PATH)
        claim = read_claim(marker_path)
        if claim:
            age = claim_age_minutes(claim)
            claimed_branch = claim.get("claimed_branch")
            if age is not None and age <= threshold and claimed_branch and claimed_branch != target_branch:
                deny(target_branch, claim, age, effective_dir, threshold)

        write_claim(marker_path, target_branch, session_id)

    sys.exit(0)


def _selftest():
    b = lambda sub, args: extract_target_branch(sub, args, ".")
    # branch switches
    assert b("checkout", " feature/x") == "feature/x"
    assert b("checkout", " -b new-branch") == "new-branch"
    assert b("checkout", " -B new-branch") == "new-branch"
    assert b("switch", " main") == "main"
    assert b("switch", " -c new-branch") == "new-branch"
    assert b("checkout", " --quiet feature/x") == "feature/x"
    assert b("checkout", ' "has space"') == "has space"
    # not branch switches -- must fail open
    assert b("checkout", "") is None
    assert b("checkout", " -- path/to/file.py") is None
    assert b("checkout", " HEAD -- src/x.py") is None
    assert b("checkout", " .") is None
    assert b("checkout", " --detach") is None
    assert b("checkout", " src/app/main.py") is None  # dotted path, ambiguous
    assert b("checkout", " -b") is None  # dangling create flag
    assert b("checkout", ' "unbalanced') is None  # shlex ValueError

    # switch has no -b; treat it as an unknown flag, not a create flag
    assert b("switch", " -b thing") == "thing"

    inv = list(find_invocations("cd /d/x && git checkout foo && echo done"))
    assert len(inv) == 1 and inv[0][0] == "checkout" and inv[0][1].strip() == "foo"
    assert len(list(find_invocations("git status"))) == 0
    assert len(list(find_invocations("git checkout a; git switch b"))) == 2

    # effective dir tracks `cd`, including past multi-char separators
    cmd = "cd /d/one && cd /d/two && git checkout foo"
    assert resolve_effective_dir(cmd, "/d/start", cmd.index("git checkout")) == to_native_path("/d/two")
    assert resolve_effective_dir("git checkout foo", "/d/start", 0) == to_native_path("/d/start")

    assert claim_age_minutes({}) is None
    assert claim_age_minutes({"claimed_at": "not-a-date"}) is None
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    assert claim_age_minutes({"claimed_at": now}) < 1

    assert to_native_path("/d/proj/x") == "D:\\proj\\x"
    assert to_native_path("relative/x") == "relative/x"
    print("guard-worktree-checkout.py: selftest OK")


if __name__ == "__main__":
    _selftest() if "--selftest" in sys.argv else main()
