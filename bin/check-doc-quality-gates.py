#!/usr/bin/env python3
"""PreToolUse hook: enforce the mechanically checkable documentation quality
gates (`skills/governance/quality-gates.md`).

Two checks, both answerable from the single edited file:
  - metadata audit: valid YAML front matter with an allowed `type`/`status`
  - dangling links: every relative Markdown link target resolves

The rest of quality-gates.md (duplicate canonical owners, stale quick-load
summaries) is a whole-repository question a per-edit hook cannot answer
without a full repo walk on every keystroke, so it stays with the periodic
audits the `governance` meta-skill instructs to run.

Scope: only inside a Claude Code plugin repo (detected by walking up for
`.claude-plugin/plugin.json`), and only its root-level Markdown Knowledge
Objects. `skills/`, `agents/`, `commands/`, `bin/`, `hooks/`, `templates/`,
`.agent/`, `.github/` and the GitHub-convention files use a different (or no)
frontmatter schema -- denying those would be a false positive.

Payload: JSON on stdin, `{"tool_name": "Write"|"Edit", "tool_input": {...},
"cwd": "..."}`. Exit 0 allows; exit 2 with stderr denies, and Claude Code
feeds that stderr back as actionable context. Fails open on any gap in the
checker itself -- never block unrelated work because the checker is unsure.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

# Approved types/statuses, sourced from documentation-standard.md's own
# "Approved Document Types" / "Approved Lifecycle Statuses" sections. Statuses
# are the UNION of that list and governance/documentation-governance.md's
# Lifecycle Rules, which additionally mandates `Superseded` for replaced ADRs
# -- a real discrepancy between the two source files. Using the union means
# this hook never denies a governance-mandated status because the sibling
# standard file's list is stale.
APPROVED_TYPES = {
    "CAP", "FEAT", "ADR", "DEC", "ARCH", "BR", "BP", "API", "EVT", "CMD",
    "QRY", "INT", "PAGE", "COMP", "COMPETENCY", "FLOW", "SEC", "NFR", "TEST",
    "AC", "QST", "ASM", "RSK", "CNS", "GUIDE", "STD", "TEMPLATE", "MAP",
    "MEM", "REF", "RMAP", "PLAN", "FR", "US", "ENT",
}

APPROVED_STATUSES = {
    "Idea", "Discovery", "Requirements", "Design", "Approved",
    "Implementation", "Completed", "Deprecated", "Superseded", "Archived",
}

# Repo-root-relative, forward-slash-normalized -- see "Scope" above.
EXCLUDED_MD_SEGMENTS = (
    "/skills/", "/agents/", "/commands/", "/bin/", "/hooks/", "/.agent/",
    "/templates/", "/node_modules/", "/.git/", "/.github/",
)

# GitHub renders these by convention and shows YAML front matter as literal
# text (worst in a PR template, pasted verbatim into every PR body).
EXCLUDED_MD_FILENAMES = {
    "contributing.md", "security.md", "code_of_conduct.md", "license.md",
}

# quality-gates.md's own old-path bullet exempts historical logs: "confirm
# zero remaining hits outside historical logs such as CHANGELOG.md". Still
# gets the metadata audit.
OLD_PATH_EXEMPT_FILENAMES = {"changelog.md"}

FRONT_MATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
FIELD_RE_TEMPLATE = r'(?im)^{field}:\s*"?([^"\r\n]+?)"?\s*$'

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
MD_REF_LINK_RE = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)")


def to_native_path(path: str) -> str:
    """Convert a Git-Bash-style absolute path ('/d/proj/...') to native
    Windows form. A native Windows interpreter does not understand Git Bash's
    drive-letter mount convention and silently resolves '/d/proj' against the
    current drive's root instead. No-op for paths already native or relative."""
    if not path:
        return path
    m = re.match(r"^/([A-Za-z])/(.*)$", path.replace("\\", "/"))
    return f"{m.group(1).upper()}:\\" + m.group(2).replace("/", "\\") if m else path


def find_repo_root(start_path: Path):
    """Walk up for `.claude-plugin/plugin.json` -- the one marker every valid
    Claude Code plugin has, whatever workspace it is deployed into."""
    current = start_path if start_path.is_dir() else start_path.parent
    for _ in range(15):
        if (current / ".claude-plugin" / "plugin.json").is_file():
            return current
        if current.parent == current:
            return None
        current = current.parent
    return None


def is_excluded_md_path(repo_relative: str) -> bool:
    normalized = "/" + repo_relative.replace("\\", "/").lower()
    if normalized.rsplit("/", 1)[-1] in EXCLUDED_MD_FILENAMES:
        return True
    return any(seg in normalized for seg in EXCLUDED_MD_SEGMENTS)


def extract_front_matter(content: str):
    """Raw front-matter block text, or None. BOM-tolerant, matching this
    codebase's `utf-8-sig` read precedent."""
    if content.startswith("\ufeff"):
        content = content[1:]
    m = FRONT_MATTER_RE.match(content)
    return m.group(1) if m else None


def extract_field(front_matter: str, field: str):
    m = re.search(FIELD_RE_TEMPLATE.format(field=field), front_matter)
    return m.group(1).strip() if m else None


def check_metadata(content: str, repo_relative: str) -> list:
    front_matter = extract_front_matter(content)
    if front_matter is None:
        return [
            f"'{repo_relative}' has no YAML front matter block (a document "
            "starting with '---', a set of fields, then '---'). Every active "
            "Markdown document in this knowledge base requires one -- see "
            "skills/documentation-standards/documentation-standard.md's Required Metadata section "
            "(id, title, type, status, owner, priority, tags, depends_on, "
            "related, last_updated)."
        ]

    problems = []
    for field, approved, label in (
        ("type", APPROVED_TYPES, "an Approved Document Type"),
        ("status", APPROVED_STATUSES, "an Approved Lifecycle Status"),
    ):
        value = extract_field(front_matter, field)
        if value is None:
            problems.append(f"'{repo_relative}' front matter has no `{field}` field.")
        elif value not in approved:
            problems.append(
                f"'{repo_relative}' front matter has `{field}: {value}`, which is not "
                f"{label} ({', '.join(sorted(approved))})."
            )
    return problems


def check_dangling_links(content: str, file_dir: Path, repo_relative: str) -> list:
    """Active old-path search, per-file proxy: every relative Markdown link
    target must resolve. Skips absolute URLs, in-page anchors, and `@alias/`
    source references (logical vocabulary per documentation-standard.md's
    Source-Code Alias Rules, not filesystem paths)."""
    problems = []
    targets = [m.group(1) for m in MD_LINK_RE.finditer(content)]
    targets += [m.group(1) for m in MD_REF_LINK_RE.finditer(content)]

    for raw in targets:
        target = raw.strip()
        if not target or target.startswith(("#", "@")):
            continue
        if urlparse(target).scheme in ("http", "https", "mailto"):
            continue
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
    """Content the file will have after this call succeeds, or None if it
    cannot be determined (caller fails open)."""
    if tool_name == "Write":
        content = tool_input.get("content")
        return content if isinstance(content, str) else None

    if tool_name != "Edit":
        return None

    old_string = tool_input.get("old_string", "")
    new_string = tool_input.get("new_string", "")
    if old_string == "":
        return new_string  # new-file-via-Edit shape
    try:
        existing = file_path.read_text(encoding="utf-8-sig")
    except OSError:
        return None
    if old_string not in existing:
        return None  # can't simulate; let the real tool surface its own error
    count = -1 if tool_input.get("replace_all") else 1
    return existing.replace(old_string, new_string, count)


def deny(problems: list):
    print(
        "check-doc-quality-gates hook: this change fails the documentation "
        "quality gates (skills/governance/quality-gates.md's Documentation Quality "
        "Gates section / Stop Conditions):\n"
        + "\n".join(f"  - {p}" for p in problems),
        file=sys.stderr,
    )
    sys.exit(2)


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        sys.exit(0)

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
            file_path = Path(to_native_path(payload.get("cwd") or os.getcwd())) / file_path
        file_path = file_path.resolve() if file_path.exists() else file_path.absolute()
    except Exception:
        sys.exit(0)  # can't resolve the path -- not this hook's problem to guess at

    if file_path.suffix.lower() != ".md":
        sys.exit(0)

    repo_root = find_repo_root(file_path)
    if repo_root is None:
        sys.exit(0)  # not inside a plugin repository

    try:
        repo_relative = str(file_path.relative_to(repo_root))
    except ValueError:
        repo_relative = str(file_path)

    if is_excluded_md_path(repo_relative):
        sys.exit(0)

    content = simulate_final_content(tool_name, tool_input, file_path)
    if content is None:
        sys.exit(0)  # couldn't determine resulting content -- fail open

    problems = check_metadata(content, repo_relative)
    if file_path.name.lower() not in OLD_PATH_EXEMPT_FILENAMES:
        problems += check_dangling_links(content, file_path.parent, repo_relative)

    if problems:
        deny(problems)
    sys.exit(0)


def _selftest():
    good = "---\ntype: GUIDE\nstatus: Approved\n---\n# Doc\n"
    assert check_metadata(good, "x.md") == []
    assert len(check_metadata("# No front matter\n", "x.md")) == 1
    assert len(check_metadata("---\ntype: NOPE\nstatus: Bogus\n---\n", "x.md")) == 2
    assert len(check_metadata("---\nowner: me\n---\n", "x.md")) == 2  # both missing

    assert is_excluded_md_path("skills/x/SKILL.md")
    assert is_excluded_md_path("CONTRIBUTING.md")
    assert not is_excluded_md_path("README.md")

    here = Path(__file__).parent
    assert check_dangling_links("[a](http://x.co) [b](#s) [c](@app/x)", here, "x.md") == []
    assert len(check_dangling_links("[d](no-such-file.md)", here, "x.md")) == 1
    assert check_dangling_links(f"[e]({Path(__file__).name})", here, "x.md") == []

    p = Path("nonexistent-for-selftest.md")
    assert simulate_final_content("Write", {"content": "hi"}, p) == "hi"
    assert simulate_final_content("Write", {}, p) is None
    assert simulate_final_content("Edit", {"old_string": "", "new_string": "new"}, p) == "new"
    assert simulate_final_content("Edit", {"old_string": "a", "new_string": "b"}, p) is None
    assert simulate_final_content("Read", {}, p) is None

    assert to_native_path("/d/proj/x") == "D:\\proj\\x"
    assert to_native_path("relative/x") == "relative/x"
    print("check-doc-quality-gates.py: selftest OK")


if __name__ == "__main__":
    _selftest() if "--selftest" in sys.argv else main()
