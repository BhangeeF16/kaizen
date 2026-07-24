#!/usr/bin/env python3
"""PreToolUse hook: prevent two concurrent Claude Code sessions from
colliding on `git checkout` / `git switch` inside a shared (non-worktree)
primary checkout.

## Why this exists

2026-07-19: two background agents were both told to work directly in the
same shared primary checkout (deliberately, to route around a
different, unrelated worktree-isolation bug). Because they ran concurrently
rather than sequentially, one agent's `git checkout` of its own branch
happened while the other's uncommitted work sat in the same shared working
directory -- stranding real work on the wrong branch until a human caught
and fixed it by hand.

Worktrees (`git worktree add`) are the actual fix for this class of
collision -- they give each session its own working directory. This hook
does not replace that; it is a backstop for the case a session is told (or
chooses) to work in a shared primary checkout anyway, matching how the
2026-07-19 incident actually happened.

## What it does

Matches `Bash` calls whose command contains a `git checkout` or `git
switch` invocation that is about to change the checked-out branch (not a
file-restore form like `git checkout -- path` or `git checkout .`), and
whose *effective working directory* (see `resolve_effective_dir` below) is
a primary checkout -- not a linked worktree of one, since worktrees are
exactly the isolation mechanism that makes this collision impossible in
the first place, so they are intentionally left alone. This hook is
product-agnostic and repo-agnostic: it does not hardcode any specific
repository's path. A primary checkout is distinguished from a linked
worktree the same way git itself does -- a linked worktree's `.git` is a
*file* pointing at the main repo's `.git/worktrees/<name>`, while a primary
checkout's `.git` is a real directory (see the `.git`-is-a-directory check
in `main()` below).

A claim marker file (`<primary-checkout>/.git/claude-agent-claim.json`)
records which branch the shared checkout is "currently claimed for" and
when that claim was made. If a live (non-stale) claim names a *different*
branch than the one about to be checked out, the checkout is denied with an
explanation recommending a dedicated worktree instead. If no conflicting
claim exists (no marker, a stale marker, or a marker already naming the
same branch), the checkout is allowed and the marker is written/refreshed
to record the newly-claimed branch.

## Payload shape

Same shape documented in `steer-knowledge-search.py` (this plugin's other
`PreToolUse` hook, captured from a real session 2026-07-18):

  {"tool_name": "Bash", "tool_input": {"command": "..."}, "cwd": "...", "session_id": "..."}

`cwd` and `session_id` are both optional in practice -- this script fails
open (exits 0, allows the call) whenever it cannot confidently determine
both an effective directory that is a primary checkout AND a concrete
target branch, on the theory that a hook that occasionally misses a real
collision is far better than one that blocks unrelated, legitimate work.

"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

CLAIM_MARKER_RELATIVE_PATH = os.path.join(".git", "claude-agent-claim.json")
DEFAULT_STALE_MINUTES = 30

GIT_CHECKOUT_SWITCH_RE = re.compile(r"\bgit\s+(checkout|switch)\b(.*)", re.DOTALL)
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
    """Convert a Git-Bash-style absolute path ('/d/FlockFlow/...') to native
    Windows form ('D:\\FlockFlow\\...'). Real filesystem operations
    (os.path.isdir, open(), os.makedirs, subprocess's 'git -C', ...) must
    run against this form: a native Windows Python interpreter does not
    understand Git Bash's drive-letter mount convention and silently
    resolves a path like '/d/FlockFlow/kaizen' relative to the
    current drive's root instead (confirmed empirically while validating
    this hook -- see ExecPlan Surprises & Discoveries). No-op for paths
    already in native form."""
    if not path:
        return path
    p = path.replace("\\", "/")
    m = re.match(r"^/([A-Za-z])/(.*)$", p)
    if m:
        return f"{m.group(1).upper()}:\\" + m.group(2).replace("/", "\\")
    return path


def resolve_effective_dir(command: str, session_cwd: str, match_start: int) -> str:
    """Walk the command's `&&`/`;`/`|`-separated segments in order, tracking
    the working directory implied by any `cd <path>` segments, up to (and
    including) the segment that contains the git checkout/switch
    invocation. This is a heuristic, not a real shell parser (matches this
    plugin's existing `steer-knowledge-search.py` convention of accepting
    simple heuristics for this class of hook) -- good enough for the
    `cd <path> && git checkout <branch>` shape the real 2026-07-19 incident
    actually used, and for the common case of no `cd` at all (effective dir
    == session cwd)."""
    current_dir = session_cwd or os.getcwd()
    consumed = 0
    for segment in SEGMENT_SPLIT_RE.split(command):
        seg_start = consumed
        seg_end = consumed + len(segment)
        consumed = seg_end + 1  # account for the separator character

        stripped = segment.strip()
        cd_match = CD_RE.match(stripped)
        if cd_match:
            target = cd_match.group(1).strip().strip('"').strip("'")
            if target and not os.path.isabs(target) and not re.match(r"^[A-Za-z]:", target) and not target.startswith("/"):
                target = os.path.join(current_dir, target)
            current_dir = target

        if seg_start <= match_start < seg_end:
            return to_native_path(current_dir)

    return to_native_path(current_dir)


def resolve_previous_branch(effective_dir: str):
    """Best-effort resolution of `git checkout -`/`git switch -`'s implicit
    target (the previously checked-out branch). Returns None on any
    failure -- callers must treat that as "could not determine a target
    branch" and fail open."""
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
    """Parse the arguments of a single `git checkout`/`git switch`
    invocation and return the branch it would leave the repo on, or None if
    this invocation is not actually a branch switch (a file-restore form
    like `git checkout -- path`, `git checkout .`, or an argument shape
    this heuristic can't confidently classify).

    Known, accepted limitation (same class already accepted for gates.py's
    own required-output heuristic per this ExecPlan's Milestone 2 notes):
    this is a heuristic over the command text, not a real argument parser.
    It is written to positively recognize the common real-world shapes
    (`git checkout <branch>`, `git checkout -b <new>`, `git switch <branch>`,
    `git switch -c <new>`, the `-` previous-branch form) and to fail open
    (return None -- "not a branch switch, don't enforce") on anything
    ambiguous, rather than risk blocking a legitimate file-restore."""
    # Stop at the end of this specific invocation only; args_text already
    # comes pre-truncated to one segment by the caller.
    text = args_text.strip()

    if not text:
        # `git checkout` / `git switch` with no args: not a branch change.
        return None

    try:
        import shlex

        tokens = shlex.split(text, posix=True)
    except ValueError:
        # Unbalanced quotes etc -- can't confidently parse, fail open.
        return None

    if "--" in tokens:
        # `git checkout <ref> -- <paths>` (or bare `-- <paths>`) restores
        # files, it does not change the current branch.
        return None

    create_flags = {"-b", "-B"} if subcommand == "checkout" else {"-c", "-C"}

    i = 0
    new_branch = None
    first_positional = None
    while i < len(tokens):
        tok = tokens[i]
        if tok in create_flags:
            if i + 1 < len(tokens):
                new_branch = tokens[i + 1]
                i += 2
                continue
            return None
        if tok in ("--detach", "-d"):
            return None  # detached HEAD: no branch identity to claim/compare
        if tok.startswith("-"):
            i += 1
            continue
        if first_positional is None:
            first_positional = tok
        i += 1

    if new_branch:
        return new_branch

    if first_positional is None:
        return None

    if first_positional == "-":
        return resolve_previous_branch(effective_dir)

    if first_positional == ".":
        return None  # `git checkout .` -- discard local changes, no branch switch

    if subcommand == "checkout" and ("/" in first_positional and "." in os.path.basename(first_positional)):
        # Looks like a file path (has a dotted extension), not a branch --
        # ambiguous for plain `checkout`, fail open rather than guess wrong.
        return None

    return first_positional


def find_invocations(command: str):
    """Yield (subcommand, args_text, match_start) for each `git checkout` /
    `git switch` invocation found in the command text, each args_text
    truncated to its own shell segment (stops at the next `&&`/`;`/`|`)."""
    for m in GIT_CHECKOUT_SWITCH_RE.finditer(command):
        subcommand = m.group(1)
        rest = m.group(2)
        seg_match = SEGMENT_SPLIT_RE.search(rest)
        args_text = rest[: seg_match.start()] if seg_match else rest
        yield subcommand, args_text, m.start()


def read_claim(marker_path: str):
    if not os.path.isfile(marker_path):
        return None
    try:
        with open(marker_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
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
    now = datetime.now(timezone.utc)
    return (now - parsed).total_seconds() / 60.0


def write_claim(marker_path: str, branch: str, session_id: str):
    payload = {
        "claimed_branch": branch,
        "claimed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "claimed_by": session_id or f"pid:{os.getpid()}",
        "note": (
            "Recorded automatically by guard-worktree-checkout.py on a "
            "git checkout/switch inside the shared primary kaizen "
            "checkout. Safe to delete by hand if stale."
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
    message = (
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
        f"  - delete the marker by hand: {marker_path}"
    )
    print(message, file=sys.stderr)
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

    invocations = list(find_invocations(command))
    if not invocations:
        sys.exit(0)

    threshold = stale_minutes()

    for subcommand, args_text, match_start in invocations:
        effective_dir = resolve_effective_dir(command, session_cwd, match_start)

        if not os.path.isdir(os.path.join(effective_dir, ".git")):
            # Not a primary (non-worktree) git repo root here -- either not a
            # git repo at all, or a linked worktree (whose .git is a *file*,
            # not a directory). Either way, out of scope: fail open. No
            # hardcoded path is checked -- this generalizes to any repo's
            # primary checkout, on any machine.
            continue

        target_branch = extract_target_branch(subcommand, args_text, effective_dir)
        if not target_branch:
            continue  # file-restore / ambiguous / no-op form -- not a branch switch

        marker_path = os.path.join(effective_dir, CLAIM_MARKER_RELATIVE_PATH)
        claim = read_claim(marker_path)

        if claim:
            age = claim_age_minutes(claim)
            claimed_branch = claim.get("claimed_branch")
            is_stale = age is None or age > threshold
            if not is_stale and claimed_branch and claimed_branch != target_branch:
                deny(target_branch, claim, age, effective_dir, threshold)

        write_claim(marker_path, target_branch, session_id)

    sys.exit(0)


if __name__ == "__main__":
    main()
