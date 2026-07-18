#!/usr/bin/env python3
"""Remove content matching a regex pattern across Markdown/YAML (or other)
files, at a selectable granularity (whole line, substring, sentence,
paragraph, section, table row, or YAML key).

Cross-platform rewrite of ai-orchestration/scripts/remove-matching-content.ps1.

Usage:
    python3 remove-matching-content.py --root <path> --pattern <regex>
        [--mode Line|Substring|Sentence|Paragraph|Section|TableRow|YamlProperty]
        [--extensions .md .yaml] [--excluded-segments \\.git\\ \\.obsidian\\]
        [--include-code-blocks] [--include-front-matter]
        [--preview] [--allow-dirty] [--dry-run]

This script is portable: it has no knowledge of any specific project's terms
or folder layout. Callers supply --root (folder to scan) and --pattern (a
regex matched against each file's content, scoped by --mode). Use --dry-run
to skip writing, --preview to see a per-line diff before it applies.

Modes:
  Line          Delete every whole line that matches (default; original behavior).
  Substring     Delete only the matched text within a line, leaving the rest intact.
  Sentence      Delete only the sentence(s) within a line that match (naive .!? splitting).
  Paragraph     Delete the whole blank-line-delimited paragraph if any line in it matches.
  Section       Delete a Markdown heading and its whole body if the heading or body matches.
  TableRow      Delete only matching data rows from a Markdown table; header/separator kept.
  YamlProperty  Delete a matching YAML key (and its nested block) from front matter or .yaml files.

Safeguards: YAML front matter and fenced code blocks are never touched by any
mode unless --include-front-matter / --include-code-blocks is passed.
Paragraph mode skips (and warns on) any paragraph that overlaps a protected
region rather than partially deleting it. TableRow mode warns if a table
would be left with zero data rows. YamlProperty mode still splices out lines
textually (so comments/formatting elsewhere in the file are preserved,
unlike a parse-and-re-serialize round trip) but, when PyYAML is installed,
validates the affected YAML block both before and after the edit and refuses
to write a file whose result would no longer parse. Writing (not --dry-run/
--preview) requires a clean git working tree under --root unless
--allow-dirty is passed, so a bad run is one `git checkout` away from undone.

Always review affected files afterward for structural residue this tool
cannot detect on its own, e.g. a table row referencing a row this run just
deleted, or a now-empty section.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

try:
    import yaml as pyyaml_module
    YAML_MODULE_AVAILABLE = True
except ImportError:
    pyyaml_module = None
    YAML_MODULE_AVAILABLE = False

DEFAULT_EXTENSIONS = [".md", ".yaml"]
DEFAULT_EXCLUDED_SEGMENTS = ["\\.git\\", "\\.obsidian\\"]

FENCE_RE = re.compile(r"^(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+")
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$")
YAML_KEY_RE = re.compile(r"^(?P<indent>\s*)(?P<key>[\w\-.]+)\s*:")
INLINE_CODE_SPLIT_RE = re.compile(r"(`[^`]*`)")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])")


def normalize_for_match(path: str) -> str:
    return path.replace("\\", "/").lower()


def is_excluded(path: str, excluded_segments) -> bool:
    normalized = normalize_for_match(path)
    for segment in excluded_segments:
        if normalize_for_match(segment) in normalized:
            return True
    return False


def check_git_clean_or_allowed(root: str, allow_dirty: bool):
    if shutil.which("git") is None:
        return

    is_repo_proc = subprocess.run(
        ["git", "-C", root, "rev-parse", "--is-inside-work-tree"],
        capture_output=True, text=True,
    )
    is_repo = is_repo_proc.returncode == 0

    if not is_repo or allow_dirty:
        return

    status_proc = subprocess.run(
        ["git", "-C", root, "status", "--porcelain", "--", "."],
        capture_output=True, text=True,
    )
    status = status_proc.stdout.strip()

    if status:
        raise SystemExit(
            f"Root '{root}' has uncommitted changes in its git working tree. "
            "Commit or stash first, or re-run with --allow-dirty (recommended "
            "only alongside --dry-run/--preview) to proceed anyway."
        )


class LineContext:
    __slots__ = (
        "text", "in_front_matter", "in_fence", "heading_level",
        "is_table_header", "is_table_separator", "is_table_data_row",
    )

    def __init__(self, text):
        self.text = text
        self.in_front_matter = False
        self.in_fence = False
        self.heading_level = 0
        self.is_table_header = False
        self.is_table_separator = False
        self.is_table_data_row = False


def get_line_context(lines):
    n = len(lines)
    contexts = [LineContext(line) for line in lines]

    i = 0
    if n > 0 and lines[0].strip() == "---":
        contexts[0].in_front_matter = True
        i = 1
        while i < n and lines[i].strip() not in ("---", "..."):
            contexts[i].in_front_matter = True
            i += 1
        if i < n:
            contexts[i].in_front_matter = True
            i += 1

    in_fence = False
    fence_char = None
    fence_len = 0
    while i < n:
        line = lines[i]
        trimmed = line.lstrip()
        fence_match = FENCE_RE.match(trimmed)
        handled = False
        if fence_match:
            marker = fence_match.group(0)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                contexts[i].in_fence = True
                handled = True
            elif marker[0] == fence_char and len(marker) >= fence_len:
                contexts[i].in_fence = True
                in_fence = False
                fence_char = None
                fence_len = 0
                handled = True

        if not handled:
            if in_fence:
                contexts[i].in_fence = True
            else:
                heading_match = HEADING_RE.match(line)
                if heading_match:
                    contexts[i].heading_level = len(heading_match.group(1))

        i += 1

    for k in range(n - 1):
        if contexts[k].in_fence or contexts[k].in_front_matter or contexts[k + 1].in_fence:
            continue
        line = lines[k]
        next_trim = lines[k + 1].strip()
        if "|" in line and TABLE_SEP_RE.match(next_trim):
            contexts[k].is_table_header = True
            contexts[k + 1].is_table_separator = True
            m = k + 2
            while m < n and "|" in lines[m] and lines[m].strip() != "" and not contexts[m].in_fence:
                contexts[m].is_table_data_row = True
                m += 1

    return contexts


def get_protected_mask(contexts, include_code, include_front_matter):
    mask = []
    for ctx in contexts:
        fm = ctx.in_front_matter and not include_front_matter
        fence = ctx.in_fence and not include_code
        mask.append(fm or fence)
    return mask


class Annotation:
    __slots__ = ("status", "new_text")

    def __init__(self):
        self.status = "Unchanged"
        self.new_text = None


def new_annotations(count):
    return [Annotation() for _ in range(count)]


def invoke_line_mode(contexts, protected, regex):
    annotations = new_annotations(len(contexts))
    for i, ctx in enumerate(contexts):
        if not protected[i] and regex.search(ctx.text):
            annotations[i].status = "Removed"
    return annotations, []


def remove_protected_substring(line, regex):
    segments = INLINE_CODE_SPLIT_RE.split(line)
    changed = False
    for s, segment in enumerate(segments):
        if segment.startswith("`"):
            continue
        new = regex.sub("", segment)
        if new != segment:
            changed = True
            segments[s] = new
    return "".join(segments), changed


def invoke_substring_mode(contexts, protected, regex):
    annotations = new_annotations(len(contexts))
    for i, ctx in enumerate(contexts):
        if protected[i]:
            continue
        new_text, changed = remove_protected_substring(ctx.text, regex)
        if changed:
            annotations[i].status = "Changed"
            annotations[i].new_text = new_text
    return annotations, []


def invoke_sentence_mode(contexts, protected, regex):
    annotations = new_annotations(len(contexts))
    for i, ctx in enumerate(contexts):
        if protected[i] or not ctx.text.strip():
            continue
        code_segments = INLINE_CODE_SPLIT_RE.split(ctx.text)
        changed = False
        for s, segment in enumerate(code_segments):
            if segment.startswith("`"):
                continue
            sentences = SENTENCE_SPLIT_RE.split(segment)
            kept = [sent for sent in sentences if not regex.search(sent)]
            new_seg = " ".join(kept)
            if new_seg != segment:
                changed = True
                code_segments[s] = new_seg
        if changed:
            annotations[i].status = "Changed"
            annotations[i].new_text = "".join(code_segments)
    return annotations, []


def invoke_paragraph_mode(contexts, protected, regex):
    n = len(contexts)
    annotations = new_annotations(n)
    warnings = []

    i = 0
    while i < n:
        if not contexts[i].text.strip():
            i += 1
            continue
        start = i
        while i < n and contexts[i].text.strip():
            i += 1
        end = i

        has_protected = False
        matches = False
        for k in range(start, end):
            if protected[k]:
                has_protected = True
            elif regex.search(contexts[k].text):
                matches = True

        if matches and has_protected:
            warnings.append(
                f"Paragraph at line {start + 1} matches but overlaps a protected "
                "region (front matter/code fence) - skipped, review manually."
            )
        elif matches:
            for k in range(start, end):
                annotations[k].status = "Removed"

    return annotations, warnings


def invoke_section_mode(contexts, protected, regex):
    n = len(contexts)
    annotations = new_annotations(n)
    warnings = []

    headings = [i for i in range(n) if contexts[i].heading_level > 0]

    for h, start in enumerate(headings):
        level = contexts[start].heading_level

        full_end = n
        for k in range(h + 1, len(headings)):
            if contexts[headings[k]].heading_level <= level:
                full_end = headings[k]
                break

        direct_end = headings[h + 1] if h + 1 < len(headings) else n

        matches = False
        for i in range(start, direct_end):
            if protected[i]:
                continue
            if regex.search(contexts[i].text):
                matches = True
                break

        if matches:
            for i in range(start, full_end):
                annotations[i].status = "Removed"

    return annotations, warnings


def invoke_table_row_mode(contexts, protected, regex):
    n = len(contexts)
    annotations = new_annotations(n)
    warnings = []

    i = 0
    while i < n:
        if contexts[i].is_table_header and (i + 1) < n and contexts[i + 1].is_table_separator:
            header_idx = i
            j = i + 2
            data_indices = []
            while j < n and contexts[j].is_table_data_row:
                data_indices.append(j)
                j += 1

            kept_count = 0
            for di in data_indices:
                if not protected[di] and regex.search(contexts[di].text):
                    annotations[di].status = "Removed"
                else:
                    kept_count += 1

            if data_indices and kept_count == 0:
                warnings.append(
                    f"Table at line {header_idx + 1} would have 0 data rows "
                    "remaining - all rows matched. Review before relying on this table."
                )

            i = j
        else:
            i += 1

    return annotations, warnings


def remove_yaml_keys_in_range(contexts, regex, annotations, start, end_exclusive):
    i = start
    while i < end_exclusive:
        line = contexts[i].text
        match = YAML_KEY_RE.match(line)
        if match:
            indent = len(match.group("indent"))
            key = match.group("key")
            if regex.search(key) or regex.search(line):
                annotations[i].status = "Removed"
                j = i + 1
                while j < end_exclusive:
                    next_line = contexts[j].text
                    if not next_line.strip():
                        break
                    next_indent = len(next_line) - len(next_line.lstrip())
                    if next_indent > indent:
                        annotations[j].status = "Removed"
                        j += 1
                    else:
                        break
                i = j
                continue
        i += 1


def invoke_yaml_property_mode(contexts, regex, is_yaml_file):
    n = len(contexts)
    annotations = new_annotations(n)
    warnings = []

    if is_yaml_file:
        remove_yaml_keys_in_range(contexts, regex, annotations, 0, n)
    else:
        fm_indices = [i for i in range(n) if contexts[i].in_front_matter]
        if fm_indices:
            start = min(fm_indices)
            end = max(fm_indices) + 1
            remove_yaml_keys_in_range(contexts, regex, annotations, start, end)

    return annotations, warnings


def get_front_matter_block_text(lines):
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        trimmed = lines[i].strip()
        if trimmed in ("---", "..."):
            if i == 1:
                return ""
            return "\n".join(lines[1:i])
    return None


def test_yaml_block_valid(yaml_text: str) -> bool:
    if not yaml_text or not yaml_text.strip():
        return True
    try:
        pyyaml_module.safe_load(yaml_text)
        return True
    except Exception:
        return False


def invoke_mode_dispatch(mode, contexts, protected, regex, is_yaml_file):
    if mode == "Line":
        return invoke_line_mode(contexts, protected, regex)
    if mode == "Substring":
        return invoke_substring_mode(contexts, protected, regex)
    if mode == "Sentence":
        return invoke_sentence_mode(contexts, protected, regex)
    if mode == "Paragraph":
        return invoke_paragraph_mode(contexts, protected, regex)
    if mode == "Section":
        return invoke_section_mode(contexts, protected, regex)
    if mode == "TableRow":
        return invoke_table_row_mode(contexts, protected, regex)
    if mode == "YamlProperty":
        return invoke_yaml_property_mode(contexts, regex, is_yaml_file)
    raise ValueError(f"Unknown mode: {mode}")


def run(args):
    root = args.root
    if not os.path.isdir(root):
        raise SystemExit(f"Root not found: {root}")

    if not args.dry_run:
        check_git_clean_or_allowed(root, args.allow_dirty)

    if args.mode == "YamlProperty" and not YAML_MODULE_AVAILABLE:
        print(
            "WARNING: PyYAML not found - YamlProperty edits will not be "
            "structurally validated; results rely on indentation heuristics only.",
            file=sys.stderr,
        )

    regex = re.compile(args.pattern, re.IGNORECASE)
    ext_set = {e.lower() for e in args.extensions}
    root_resolved = os.path.abspath(root)

    total_removed = 0
    total_changed = 0
    changed_files = []

    for dirpath, _dirnames, filenames in os.walk(root):
        for filename in filenames:
            _base, ext = os.path.splitext(filename)
            if ext.lower() not in ext_set:
                continue
            full_path = os.path.join(dirpath, filename)
            if is_excluded(full_path, args.excluded_segments):
                continue

            with open(full_path, "r", encoding="utf-8-sig", errors="replace") as f:
                lines = f.read().splitlines()

            if not lines:
                continue

            contexts = get_line_context(lines)
            protected_mask = get_protected_mask(
                contexts, args.include_code_blocks, args.include_front_matter
            )
            ext_lower = ext.lower()
            is_yaml_file = ext_lower in (".yaml", ".yml")

            annotations, mode_warnings = invoke_mode_dispatch(
                args.mode, contexts, protected_mask, regex, is_yaml_file
            )
            relative = os.path.relpath(full_path, root_resolved)

            for w in mode_warnings:
                print(f"WARNING: {relative}: {w}", file=sys.stderr)

            removed_count = sum(1 for a in annotations if a.status == "Removed")
            changed_count = sum(1 for a in annotations if a.status == "Changed")

            if removed_count == 0 and changed_count == 0:
                continue

            if args.preview:
                print(f"== {relative} ==")
                for i, line in enumerate(lines):
                    if annotations[i].status == "Removed":
                        print(f"  {i + 1:>5} - {line}")
                    elif annotations[i].status == "Changed":
                        print(f"  {i + 1:>5} - {line}")
                        print(f"  {i + 1:>5} + {annotations[i].new_text}")
                print()

            new_lines = []
            for i, line in enumerate(lines):
                if annotations[i].status == "Removed":
                    continue
                elif annotations[i].status == "Changed":
                    new_lines.append(annotations[i].new_text)
                else:
                    new_lines.append(line)

            if args.mode == "YamlProperty" and YAML_MODULE_AVAILABLE:
                if is_yaml_file:
                    validation_text = "\n".join(new_lines)
                else:
                    validation_text = get_front_matter_block_text(new_lines)
                if validation_text and not test_yaml_block_valid(validation_text):
                    print(
                        f"WARNING: {relative}: resulting YAML failed to parse after "
                        f"removal - skipping changes to this file. Review pattern "
                        f"'{args.pattern}' manually.",
                        file=sys.stderr,
                    )
                    continue

            changed_files.append((relative, removed_count, changed_count))
            total_removed += removed_count
            total_changed += changed_count

            if not args.dry_run:
                with open(full_path, "w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(new_lines))
                    if new_lines:
                        f.write("\n")

    if not changed_files:
        print(f"No changes for pattern: {args.pattern} (mode: {args.mode})")
        return

    print(
        f"Removed {total_removed} line(s), changed {total_changed} line(s) "
        f"across {len(changed_files)} file(s) [mode: {args.mode}]:"
    )
    print()

    for relative, removed_count, changed_count in changed_files:
        print(f"  {relative}: {removed_count} removed, {changed_count} changed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", required=True)
    parser.add_argument("--pattern", required=True)
    parser.add_argument(
        "--mode",
        choices=["Line", "Substring", "Sentence", "Paragraph", "Section", "TableRow", "YamlProperty"],
        default="Line",
    )
    parser.add_argument("--extensions", nargs="+", default=DEFAULT_EXTENSIONS)
    parser.add_argument("--excluded-segments", nargs="+", default=DEFAULT_EXCLUDED_SEGMENTS)
    parser.add_argument("--include-code-blocks", action="store_true")
    parser.add_argument("--include-front-matter", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--allow-dirty", action="store_true")
    parser.add_argument(
        "--dry-run", "--what-if", dest="dry_run", action="store_true",
        help="Compute and report changes without writing any file.",
    )
    args = parser.parse_args()

    run(args)


if __name__ == "__main__":
    main()
