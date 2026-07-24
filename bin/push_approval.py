"""Shared logic for the push/PR-authorization marker: this plugin's own
state-root resolution, repository/branch identification, and marker file
read/write/consume helpers.

Used by both `deny-unauthorized-push.py` (the PreToolUse hook -- only ever
reads and consumes a marker, never creates one) and `approve-push.py` (the
only script allowed to create one). Factored into one shared module so the
two enforcement paths cannot silently drift apart.

Marker location: `<this-plugin's-own-root>/.agent/push-approvals/
<repo-name>-<branch-name>.json`. This plugin is product-agnostic and
deployable standalone -- it does not assume any host workspace shape (a
multi-repo hub, a single repo, or anything else) above whatever repository
a guarded push/PR command happens to run in. Resolving the marker location
against this plugin's *own* installed root (see `plugin_state_root` below,
found the same `__file__`-relative way `steer-knowledge-search.py`'s
`plugin_root()` already does) sidesteps that entirely: the location is
always the same regardless of what, if anything, sits above the project
being worked on.
"""

import datetime
import json
import os
import re
import subprocess

# A marker is "short-lived": if it sits unconsumed longer than this, treat
# it as expired rather than valid forever. Keeps an old, forgotten approval
# from quietly authorizing an unrelated later push.
MARKER_TTL_SECONDS = 30 * 60  # 30 minutes

PUSH_RE = re.compile(r"\bgit\s+push\b")
GH_PR_CREATE_RE = re.compile(r"\bgh\s+pr\s+create\b")
GH_PR_MERGE_RE = re.compile(r"\bgh\s+pr\s+merge\b")

# Everything after "git push" up to the next shell control operator (&&,
# ||, ;, |) or end of string -- lets us isolate just this invocation's own
# arguments even when it's part of a longer chained command.
PUSH_ARGS_RE = re.compile(r"\bgit\s+push(?P<args>[^&|;]*)")


def guarded_command_kind(command: str):
    """Returns 'push', 'gh-pr-create', 'gh-pr-merge', or None."""
    if not command:
        return None
    if PUSH_RE.search(command):
        return "push"
    if GH_PR_CREATE_RE.search(command):
        return "gh-pr-create"
    if GH_PR_MERGE_RE.search(command):
        return "gh-pr-merge"
    return None


def plugin_state_root() -> str:
    """This plugin's own root directory, resolved from this file's own
    location (this module lives at <plugin-root>/bin/push_approval.py) --
    reliable regardless of which project's repository a guarded push/PR
    command actually runs in, and independent of any assumption about what,
    if anything, sits above it. Always succeeds -- there is no "not found"
    case to handle, unlike the workspace-root sniffing this replaced."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run_git(args, cwd):
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def resolve_repo_name(repo_dir: str) -> str:
    """Logical repository name, stable across worktrees of the same repo:
    prefer the `origin` remote's own name (e.g. 'kaizen' from
    '.../BhangeeF16/kaizen.git'), since multiple worktrees of one
    repo should share one approval namespace. Falls back to the git
    toplevel folder's own name when no origin remote is configured."""
    origin_url = _run_git(["remote", "get-url", "origin"], repo_dir)
    if origin_url:
        name = origin_url.rstrip("/")
        name = name.rsplit("/", 1)[-1]
        if name.endswith(".git"):
            name = name[: -len(".git")]
        if name:
            return name

    toplevel = _run_git(["rev-parse", "--show-toplevel"], repo_dir)
    if toplevel:
        return os.path.basename(toplevel.rstrip("/"))

    return os.path.basename(os.path.abspath(repo_dir))


def resolve_current_branch(repo_dir: str):
    branch = _run_git(["rev-parse", "--abbrev-ref", "HEAD"], repo_dir)
    if branch and branch != "HEAD":
        return branch
    return None


def extract_branch_from_push_command(command: str, repo_dir: str):
    """Best-effort: parse the branch actually being pushed out of a `git
    push` command's own arguments, so an explicit refspec (e.g. `git push
    origin feature-x:main`) is honored rather than assumed to always match
    the currently checked-out branch. Returns None if the command has no
    explicit branch argument (e.g. bare `git push` or `git push <remote>`),
    in which case the caller should fall back to the current branch."""
    match = PUSH_ARGS_RE.search(command)
    if not match:
        return None

    args_str = match.group("args")
    tokens = args_str.split()
    positional = [tok for tok in tokens if not tok.startswith("-")]

    if len(positional) < 2:
        # Zero positional args (bare push) or just a remote name -- no
        # explicit branch named in the command itself.
        return None

    refspec = positional[1]
    local_ref = refspec.split(":", 1)[0]
    if not local_ref or local_ref.upper() == "HEAD":
        return None
    # Strip a leading refs/heads/ if present.
    if local_ref.startswith("refs/heads/"):
        local_ref = local_ref[len("refs/heads/"):]
    return local_ref


def _sanitize_for_filename(value: str) -> str:
    # Branch names legally contain "/", which cannot appear in a single
    # flat filename -- flatten it rather than nesting subdirectories, so
    # the hook and the approval script always agree on one exact path.
    return value.replace("/", "__").replace("\\", "__")


def marker_path(state_root: str, repo_name: str, branch_name: str) -> str:
    filename = f"{_sanitize_for_filename(repo_name)}-{_sanitize_for_filename(branch_name)}.json"
    return os.path.join(state_root, ".agent", "push-approvals", filename)


def find_marker(state_root: str, repo_name: str, branch_name: str):
    """Returns (path, marker_dict_or_None). A marker is considered absent
    (None) if the file doesn't exist, is malformed, doesn't match the exact
    repo/branch it's being checked against, or is older than
    MARKER_TTL_SECONDS."""
    path = marker_path(state_root, repo_name, branch_name)

    if not os.path.isfile(path):
        return path, None

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return path, None

    if data.get("repo") != repo_name or data.get("branch") != branch_name:
        return path, None

    approved_at_raw = data.get("approved_at", "")
    try:
        approved_at = datetime.datetime.fromisoformat(approved_at_raw.replace("Z", "+00:00"))
    except ValueError:
        return path, None

    now = datetime.datetime.now(datetime.timezone.utc)
    age_seconds = (now - approved_at).total_seconds()
    if age_seconds < 0 or age_seconds > MARKER_TTL_SECONDS:
        return path, None

    return path, data


def consume_marker(path: str):
    """Deletes the marker file. Called only after a matching push has been
    allowed through, so a second push needs a second explicit approval."""
    try:
        os.remove(path)
    except OSError:
        pass


def write_marker(state_root: str, repo_name: str, branch_name: str, note: str, approved_by: str) -> str:
    path = marker_path(state_root, repo_name, branch_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {
        "repo": repo_name,
        "branch": branch_name,
        "approved_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "approved_by": approved_by,
        "note": note,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    return path
