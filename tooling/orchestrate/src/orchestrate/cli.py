from __future__ import annotations

import argparse
import sys


def _stub(name: str):
    def handler(args: argparse.Namespace) -> int:
        print(f"orchestrate {name}: not yet implemented")
        return 1

    return handler


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="orchestrate",
        description="Deterministic conductor for the ai-orchestration process/stage rulebook.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    lint = subparsers.add_parser(
        "lint", help="Validate the rulebook against its schemas and cross-reference rules."
    )
    lint.set_defaults(func=_stub("lint"))

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
