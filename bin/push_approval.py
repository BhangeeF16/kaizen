"""Shared logic for Milestone 1's push/PR-authorization marker: workspace-root
resolution, repository/branch identification, and marker file read/write/
consume helpers.

Used by both `deny-unauthorized-push.py` (the PreToolUse hook -- only ever
reads and consumes a marker, never creates one) and `approve-push.py` (the
only script allowed to create one). Factored into one shared module so the
two enforcement paths cannot silently drift apart, the same reasoning the
2026-07-20 plugin-hook-enforcement-layer ExecPlan's Milestone 2 uses for
wrapping `gates.py`'s own `evaluate()` rather than reimplementing it.

Marker location: `.agent/push-approvals/<repo-name>-<branch-name>.json`,
relative to the FlockFlow workspace root (`D:\\FlockFlow` on this machine --
resolved dynamically below, never hardcoded), per the ExecPlan's own
candidate location. `.agent/` is this workspace's established untracked,
hub-level location for exactly this kind of local state.
"""

import datetime
import json
import os
import re
import subprocess

# A marker is "short-lived": if it sits unconsumed longer than this, treat
# it as expired rather than valid forever. Matches the same staleness
# reasoning the ExecPlan's Idempotence and Recovery section applies to
# Milestone 4's claim marker, and keeps an old, forgotten approval from
# quietly authorizing an unrelated later push.
MARKER_TTL_SECONDS = 30 * 60  # 30 minutes

WORKSPACE_ROOT_MARKERS = ("AGENTS.md", "repository.manifest.yaml")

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


def _is_git_repo_root(path: str) -> bool:
    """True if `path` is itself inside a git working tree. Every spoke
    repository's own root (ai-orchestration, and each of its worktrees)
    happens to *also* carry an AGENTS.md and a repository.manifest.yaml of
    its own -- each repo documents itself the same way the hub does -- so
    that pair alone does not uniquely identify the FlockFlow hub root.
    What does: the hub root, `D:\\FlockFlow`, is explicitly documented
    (AGENTS.md) as NOT itself a git repository, while every spoke repo
    root and every worktree of one always is."""
    try:
        result = subprocess.run(
            ["git", "-C", path, "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and result.stdout.strip() == "true"


def find_workspace_root(start_dir: str):
    """Walk upward from start_dir looking for the FlockFlow workspace root:
    the directory that directly contains both AGENTS.md and
    repository.manifest.yaml (true for exactly D:\\FlockFlow today, and for
    any machine following the same hub layout) AND is not itself inside a
    git working tree (ruling out a spoke repository's own root or any
    worktree of one, which carry the same two filenames but sit one or two
    levels below the actual hub). Returns None if not found before
    reaching the filesystem root."""
    current = os.path.abspath(start_dir)
    while True:
        has_markers = all(os.path.isfile(os.path.join(current, name)) for name in WORKSPACE_ROOT_MARKERS)
        if has_markers and not _is_git_repo_root(current):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent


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
    prefer the `origin` remote's own name (e.g. 'ai-orchestration' from
    '.../BhangeeF16/ai-orchestration.git'), since multiple worktrees of one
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


def marker_path(workspace_root: str, repo_name: str, branch_name: str) -> str:
    filename = f"{_sanitize_for_filename(repo_name)}-{_sanitize_for_filename(branch_name)}.json"
    return os.path.join(workspace_root, ".agent", "push-approvals", filename)


def find_marker(workspace_root: str, repo_name: str, branch_name: str):
    """Returns (path, marker_dict_or_None). A marker is considered absent
    (None) if the file doesn't exist, is malformed, doesn't match the exact
    repo/branch it's being checked against, or is older than
    MARKER_TTL_SECONDS."""
    path = marker_path(workspace_root, repo_name, branch_name)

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


def write_marker(workspace_root: str, repo_name: str, branch_name: str, note: str, approved_by: str) -> str:
    path = marker_path(workspace_root, repo_name, branch_name)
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
