#!/usr/bin/env python3
"""Scan a folder for literal terms across Markdown/YAML (or other) files.

Cross-platform rewrite of ai-orchestration/scripts/find-references.ps1.

Usage:
    python3 find-references.py --root <path> --terms <term> [<term> ...] [--extensions .md .yaml] [--excluded-segments \\.git\\ \\.obsidian\\]

This script is portable: it has no knowledge of any specific project's terms
or folder layout. Callers supply --root (the folder to scan) and --terms
(literal strings to find). Use it to locate leftover references to a deleted
file, a retired concept, or a hardcoded sibling-repo name/path before
removing them -- e.g. confirming a repo split left no dangling mentions.
"""

import argparse
import os
import re
import sys

DEFAULT_EXTENSIONS = [".md", ".yaml"]
DEFAULT_EXCLUDED_SEGMENTS = ["\\.git\\", "\\.obsidian\\"]


def normalize_for_match(path: str) -> str:
    return path.replace("\\", "/").lower()


def is_excluded(path: str, excluded_segments) -> bool:
    normalized = normalize_for_match(path)
    for segment in excluded_segments:
        if normalize_for_match(segment) in normalized:
            return True
    return False


def find_references(root: str, terms, extensions, excluded_segments):
    if not os.path.isdir(root):
        raise SystemExit(f"Root not found: {root}")

    pattern = "|".join(re.escape(term) for term in terms)
    regex = re.compile(pattern, re.IGNORECASE)

    ext_set = {e.lower() for e in extensions}
    root_resolved = os.path.abspath(root)

    results = []  # list of (relative_path, line_no, matched_term, line_text)

    for dirpath, _dirnames, filenames in os.walk(root):
        for filename in filenames:
            _base, ext = os.path.splitext(filename)
            if ext.lower() not in ext_set:
                continue
            full_path = os.path.join(dirpath, filename)
            if is_excluded(full_path, excluded_segments):
                continue

            relative = os.path.relpath(full_path, root_resolved)

            try:
                with open(full_path, "r", encoding="utf-8-sig", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError as exc:
                print(f"WARNING: could not read {full_path}: {exc}", file=sys.stderr)
                continue

            for i, line in enumerate(lines):
                match = regex.search(line)
                if match:
                    results.append((relative, i + 1, match.group(0), line.strip()))

    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--terms", required=True, nargs="+")
    parser.add_argument("--extensions", nargs="+", default=DEFAULT_EXTENSIONS)
    parser.add_argument("--excluded-segments", nargs="+", default=DEFAULT_EXCLUDED_SEGMENTS)
    args = parser.parse_args()

    results = find_references(args.root, args.terms, args.extensions, args.excluded_segments)

    if not results:
        print(f"No references found for: {', '.join(args.terms)}")
        return

    # Group by file, preserving first-seen order within a file, sorted by file name.
    by_file = {}
    for relative, line_no, term, text in results:
        by_file.setdefault(relative, []).append((line_no, term, text))

    total = len(results)
    file_count = len(by_file)
    print(f"Found {total} reference(s) across {file_count} file(s):")
    print()

    for relative in sorted(by_file.keys()):
        print(relative)
        for line_no, _term, text in by_file[relative]:
            print(f"  {line_no}: {text}")
        print()


if __name__ == "__main__":
    main()
