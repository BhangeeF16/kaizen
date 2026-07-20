#!/usr/bin/env python3
"""PreToolUse hook: mechanically enforce the checkable subset of
`governance/quality-gates.md`'s "Documentation Quality Gates" section and
"Stop Conditions" list that `bin/gate-orchestrate-transition.py` does not
already cover.

Why this exists (2026-07-20, Milestone 2 of the
`2026-07-20-plugin-full-content-migration.md` ExecPlan, added as an
in-flight scope addition to that milestone): `gate-orchestrate-transition.py`
already mechanically enforces `quality-gates.md`'s "Stage State Gates" list
by calling `gates.py`'s real `evaluate()` on every `orchestrate transition`
call. It does not touch the separate "Documentation Quality Gates" section
or the rest of "Stop Conditions" -- the metadata audit (every active
Markdown file has valid YAML front matter with an allowed `type`/`status`),
the manifest path validation audit (every path referenced inside a
`*.manifest.yaml` file resolves to a real file), and the active old-path
search (no active document links to a path that doesn't exist). Those three
are genuinely mechanical -- a script can check them without judgment -- so
this hook closes that specific gap. Everything else in `quality-gates.md`
(structure audit against `repository.manifest.yaml`'s registered top-level
folders, duplicate-canonical-owner detection, quick-load files pointing at
stale summaries) requires comparing the edited file against the rest of the
repository's current state, not just the one file being written -- that is
a whole-repository question a single-file PreToolUse hook cannot answer
correctly on every keystroke-level edit without a full repo walk per edit,
so those stay covered only by the periodic audits the `governance` meta-skill
instructs to run before accepting a broad change (see
`skills/governance/SKILL.md`), not by this hook. See this milestone's
Decision Log entry in the governing ExecPlan for the full checkable /
uncovered / judgment-only classification this scoping is based on.

Scope: this hook only enforces the metadata audit within a repository that
actually uses this documentation standard (detected by finding a
`repository.manifest.yaml` walking up from the edited file), and only
against files this standard was actually written to govern -- the knowledge
base's own Markdown Knowledge Objects (competencies/, processes/, stages/,
playbooks/, standards/, manifests/, governance/, product-knowledge content,
and root-level GUIDE docs). It deliberately excludes `skills/`, `agents/`,
`bin/`, `hooks/`, and `.agent/` -- those are Claude Code plugin-native or
session-local content using a different (or no) frontmatter schema
(`SKILL.md`'s own `name`/`description` shape, or an ExecPlan's explicitly
frontmatter-free shape per `standards/exec-plans-standard.md`), not this
standard's `id/title/type/status/...` envelope -- and `templates/` bundled
skeleton content, which is deliberately generic and uncanonicalized until a
user copies it into their own project. Denying an edit to any of those would
be a false positive, not a real documentation-quality problem.

Payload shape (same contract as the existing hooks in this plugin): JSON on
stdin, `{"tool_name": "Write"|"Edit", "tool_input": {...}, "cwd": "..."}`.
Exit 0 with no output to allow the call. Exit 2 with an explanation on
stderr to deny it -- Claude Code feeds that explanation back to Claude as
actionable context, matching `steer-knowledge-search.py`'s established
contract. Fails open (exits 0) on any infrastructure gap it cannot resolve
(file unreadable, repo root not found, front-matter unparseable in a way
that suggests a tooling bug rather than a real violation) -- per this
plugin's own `agent-conduct.md`/existing-hook precedent of never blocking
unrelated work because of a gap in the checker itself.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# Approved Document Types and Lifecycle Statuses, sourced from
# standards/documentation-standard.md's own "Approved Document Types" and
# "Approved Lifecycle Statuses" sections.
#
# Statuses are the UNION of documentation-standard.md's own list (Idea,
# Discovery, Requirements, Design, Approved, Implementation, Completed,
# Deprecated, Archived) and governance/documentation-governance.md's
# "Lifecycle Rules" list, which additionally names and requires `Superseded`
# for ADRs a later decision replaced. This is a genuine, pre-existing
# discrepancy between the two source files (documentation-standard.md's own
# list never mentions `Superseded` even though governance explicitly
# mandates using it) -- recorded as a Surprise & Discovery in this
# milestone's governing ExecPlan rather than silently "fixed" by picking one
# list; using the union here means this hook does not deny a legitimately
# governance-mandated status because the sibling standard file's own list
# happens to be stale.
# ---------------------------------------------------------------------------

APPROVED_TYPES = {
    "CAP", "FEAT", "ADR", "DEC", "ARCH", "BR", "BP", "API", "EVT", "CMD",
    "QRY", "INT", "PAGE", "COMP", "COMPETENCY", "FLOW", "SEC", "NFR", "TEST",
    "AC", "QST", "ASM", "RSK", "CNS", "GUIDE", "STD", "TEMPLATE", "MAP",
    "MEM", "REF", "RMAP", "PLAN",
}

APPROVED_STATUSES = {
    "Idea", "Discovery", "Requirements", "Design", "Approved",
    "Implementation", "Completed", "Deprecated", "Superseded", "Archived",
}

# Path segments (repo-root-relative, forward-slash-normalized) this hook
# never enforces the metadata audit against -- see module docstring "Scope".
EXCLUDED_MD_SEGMENTS = (
    "/skills/", "/agents/", "/bin/", "/hooks/", "/.agent/", "/templates/",
    "/node_modules/", "/.git/",
)

# CHANGELOG.md is a documented exception to the *old-path* / dangling-link
# check specifically (quality-gates.md's own "Active old-path search" bullet
# names it: "confirm zero remaining hits outside historical logs such as
# CHANGELOG.md") -- it is expected to keep mentioning retired paths as
# history. It still gets the metadata audit (it has real front matter, per
# direct read of this repo's own CHANGELOG.md).
OLD_PATH_EXEMPT_FILENAMES = {"changelog.md"}

FRONT_MATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
FIELD_RE_TEMPLATE = r'(?im)^{field}:\s*"?([^"\r\n]+?)"?\s*$'

MANIFEST_VALUE_RE = re.compile(r"(?m)^\s*[\w.\-]+:\s*(.+?)\s*$")

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
MD_REF_LINK_RE = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)")


def to_native_path(path: str) -> str:
    """Convert a Git-Bash-style absolute path ('/d/FlockFlow/...') to native
    Windows form -- same fix already proven necessary by
    `gate-orchestrate-transition.py`'s and `guard-worktree-checkout.py`'s
    own `to_native_path()` helpers on this exact machine. No-op for paths
    already native or not absolute."""
    if not path:
        return path
    p = path.replace("\\", "/")
    m = re.match(r"^/([A-Za-z])/(.*)$", p)
    if m:
        return f"{m.group(1).upper()}:\\" + m.group(2).replace("/", "\\")
    return path


def find_repo_root(start_path: Path):
    """Walks upward from `start_path` (a file or directory) looking for a
    `repository.manifest.yaml`. Returns the containing directory, or None if
    none is found within a reasonable number of levels (this hook only
    applies inside a repository that actually uses this documentation
    standard's manifest convention)."""
    current = start_path if start_path.is_dir() else start_path.parent
    for _ in range(15):
        if (current / "repository.manifest.yaml").is_file():
            return current
        if current.parent == current:
            return None
        current = current.parent
    return None


def is_excluded_md_path(repo_relative: str) -> bool:
    normalized = "/" + repo_relative.replace("\\", "/").lower()
    return any(seg in normalized for seg in EXCLUDED_MD_SEGMENTS)


def extract_front_matter(content: str):
    """Returns the raw front-matter block text, or None if the document
    doesn't start with one (content is checked after stripping a possible
    UTF-8 BOM, matching this codebase's own `find-references.py` precedent
    of reading files as `utf-8-sig`)."""
    if content.startswith("﻿"):
        content = content[1:]
    m = FRONT_MATTER_RE.match(content)
    if not m:
        return None
    return m.group(1)


def extract_field(front_matter: str, field: str):
    m = re.search(FIELD_RE_TEMPLATE.format(field=field), front_matter)
    return m.group(1).strip() if m else None


def check_metadata(content: str, repo_relative: str) -> list:
    """Metadata audit: every active Markdown file must have YAML front
    matter with an allowed `type` and `status` -- per quality-gates.md's own
    "Documentation Quality Gates" metadata-audit bullet and Stop Conditions
    ("a changed active Markdown file lacks YAML front matter")."""
    front_matter = extract_front_matter(content)
    if front_matter is None:
        return [
            f"'{repo_relative}' has no YAML front matter block (a document "
            "starting with '---', a set of fields, then '---'). Every active "
            "Markdown document in this knowledge base requires one -- see "
            "standards/documentation-standard.md's Required Metadata section "
            "(id, title, type, status, owner, priority, tags, depends_on, "
            "related, last_updated)."
        ]

    problems = []
    doc_type = extract_field(front_matter, "type")
    if doc_type is None:
        problems.append(f"'{repo_relative}' front matter has no `type` field.")
    elif doc_type not in APPROVED_TYPES:
        problems.append(
            f"'{repo_relative}' front matter has `type: {doc_type}`, which is not "
            f"an Approved Document Type ({', '.join(sorted(APPROVED_TYPES))})."
        )

    status = extract_field(front_matter, "status")
    if status is None:
        problems.append(f"'{repo_relative}' front matter has no `status` field.")
    elif status not in APPROVED_STATUSES:
        problems.append(
            f"'{repo_relative}' front matter has `status: {status}`, which is not "
            f"an Approved Lifecycle Status ({', '.join(sorted(APPROVED_STATUSES))})."
        )

    return problems


def check_manifest_paths(content: str, repo_root: Path, repo_relative: str) -> list:
    """Manifest path validation: every `$root/...`-prefixed scalar value in
    a `*.manifest.yaml` file must resolve to a real file or directory.
    Values containing '<' or '>' (e.g. `$root/<area>/`) are documented
    patterns, not literal paths, and are skipped."""
    problems = []
    for m in MANIFEST_VALUE_RE.finditer(content):
        raw = m.group(1).strip().strip('"').strip("'")
        if not raw.startswith("$root/"):
            continue
        if "<" in raw or ">" in raw:
            continue
        rel = raw[len("$root/"):]
        resolved = repo_root / rel
        if not resolved.exists():
            problems.append(
                f"'{repo_relative}' references '{raw}', which does not resolve to "
                f"a real file or directory under '{repo_root}'."
            )
    return problems


def check_dangling_links(content: str, file_dir: Path, repo_relative: str) -> list:
    """Active old-path search (pragmatic per-file proxy): every relative
    Markdown link target in this file must resolve to a real file. Skips
    absolute URLs (http/https/mailto), pure in-page anchors (#section), and
    source-alias references (@backend/... and similar, which are logical
    vocabulary per documentation-standard.md's Source-Code Alias Rules, not
    real filesystem paths from this file's location)."""
    problems = []
    targets = [m.group(1) for m in MD_LINK_RE.finditer(content)]
    targets += [m.group(1) for m in MD_REF_LINK_RE.finditer(content)]

    for raw in targets:
        target = raw.strip()
        if not target or target.startswith("#"):
            continue
        if target.startswith("@"):
            continue  # source alias, not a filesystem path
        parsed = urlparse(target)
        if parsed.scheme in ("http", "https", "mailto"):
            continue
        # Strip an in-file anchor suffix before resolving.
        path_part = target.split("#", 1)[0]
        if not path_part:
            continue
        resolved = (file_dir / path_part).resolve()
        if not resolved.exists():
            problems.append(
                f"'{repo_relative}' links to '{raw}', which does not resolve to "
                f"an existing file (resolved: '{resolved}')."
            )
    return problems


def simulate_final_content(tool_name: str, tool_input: dict, file_path: Path):
    """Returns the content the file will have after this tool call succeeds,
    or None if it cannot be determined (caller should fail open)."""
    if tool_name == "Write":
        content = tool_input.get("content")
        return content if isinstance(content, str) else None

    if tool_name == "Edit":
        old_string = tool_input.get("old_string", "")
        new_string = tool_input.get("new_string", "")
        replace_all = bool(tool_input.get("replace_all", False))
        try:
            existing = file_path.read_text(encoding="utf-8-sig")
        except OSError:
            return None
        if old_string == "":
            # New-file-via-Edit shape some tool implementations allow.
            return new_string
        if old_string not in existing:
            return None  # can't reliably simulate; let the real tool surface its own error
        if replace_all:
            return existing.replace(old_string, new_string)
        return existing.replace(old_string, new_string, 1)

    return None


def deny(problems: list):
    header = (
        "check-doc-quality-gates hook: this change fails the documentation "
        "quality gates (governance/quality-gates.md's Documentation Quality "
        "Gates section / Stop Conditions):\n"
    )
    print(header + "\n".join(f"  - {p}" for p in problems), file=sys.stderr)
    sys.exit(2)


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        sys.exit(0)  # malformed payload -- fail open

    tool_name = payload.get("tool_name", "")
    if tool_name not in ("Write", "Edit"):
        sys.exit(0)

    tool_input = payload.get("tool_input", {}) or {}
    raw_path = tool_input.get("file_path", "")
    if not raw_path:
        sys.exit(0)

    try:
        file_path = Path(to_native_path(raw_path))
        if not file_path.is_absolute():
            cwd = to_native_path(payload.get("cwd") or os.getcwd())
            file_path = (Path(cwd) / file_path)
        file_path = file_path.resolve() if file_path.exists() else file_path.absolute()
    except Exception:
        sys.exit(0)  # can't resolve the path -- not this hook's problem to guess at

    suffix = file_path.suffix.lower()
    is_md = suffix == ".md"
    is_manifest = file_path.name.endswith(".manifest.yaml")

    if not is_md and not is_manifest:
        sys.exit(0)  # nothing this hook checks applies to this file type

    repo_root = find_repo_root(file_path)
    if repo_root is None:
        sys.exit(0)  # not inside a repository using this documentation standard

    try:
        repo_relative = str(file_path.relative_to(repo_root))
    except ValueError:
        repo_relative = str(file_path)

    content = simulate_final_content(tool_name, tool_input, file_path)
    if content is None:
        sys.exit(0)  # couldn't determine resulting content -- fail open

    problems = []

    if is_manifest:
        problems += check_manifest_paths(content, repo_root, repo_relative)

    if is_md and not is_excluded_md_path(repo_relative):
        problems += check_metadata(content, repo_relative)
        if file_path.name.lower() not in OLD_PATH_EXEMPT_FILENAMES:
            problems += check_dangling_links(content, file_path.parent, repo_relative)

    if problems:
        deny(problems)

    sys.exit(0)


if __name__ == "__main__":
    main()
