from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .crossref import crossref
from .loader import find_root, load_rulebook


def _lint(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve() if args.root else find_root()
    rb, schema_findings = load_rulebook(root)
    findings = schema_findings + crossref(rb)

    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warning"]

    if args.json:
        print(
            json.dumps(
                {
                    "findings": [
                        {"severity": f.severity, "file": f.file, "locus": f.locus, "message": f.message}
                        for f in findings
                    ],
                    "errors": len(errors),
                    "warnings": len(warnings),
                },
                indent=2,
            )
        )
    else:
        for f in findings:
            label = "ERROR" if f.severity == "error" else "WARN"
            print(f"{label} {f.file} :: {f.locus} :: {f.message}")
        file_count = 4 + len(rb.processes) + len(rb.stages)  # 3 manifests + role manifest + files
        print(f"{len(errors)} errors, {len(warnings)} warnings across {file_count} files")

    return 1 if errors else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="orchestrate",
        description="Deterministic conductor for the ai-orchestration process/stage rulebook.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    lint = subparsers.add_parser(
        "lint", help="Validate the rulebook against its schemas and cross-reference rules."
    )
    lint.add_argument("--root", default=None, help="Path to the ai-orchestration repository root.")
    lint.add_argument("--json", action="store_true", help="Print findings as JSON.")
    lint.set_defaults(func=_lint)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
