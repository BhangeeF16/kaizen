#!/usr/bin/env python3
"""kaizen CLI -- thin argparse dispatcher over kaizen_graph.py (`graph`
verbs) and kaizen_run.py (`run` verbs). No business logic lives here.

    kaizen.py graph init [--path DIR]
    kaizen.py graph new <type> --title T --field k=v... [--related ID...]
    kaizen.py graph get <id>
    kaizen.py graph update <id> --field k=v... [--status S]
    kaizen.py graph remove <id>
    kaizen.py graph deprecate <id> [--superseded-by ID]
    kaizen.py graph link <id> <id>
    kaizen.py graph unlink <id> <id>
    kaizen.py graph query [--type T] [--domain D] [--status S] [--semantic "text"]
    kaizen.py graph context <id>
    kaizen.py graph reindex

    kaizen.py run init <target> [--id RUN-ID]
    kaizen.py run advance --stage S --step T --role R --result RES [--blocking "q1;q2"]
    kaizen.py run status [<run-id>]
    kaizen.py run link-nodes <run-id> --created ID... --updated ID...
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaizen_graph  # noqa: E402
import kaizen_run  # noqa: E402

DEFAULT_GRAPH_PATH = ".kaizen/graph"
DEFAULT_RUNS_PATH = ".kaizen/runs"


def _parse_fields(pairs: list) -> dict:
    fields = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise ValueError(f"--field expects key=value, got '{pair}'")
        key, value = pair.split("=", 1)
        fields[key.strip()] = value.strip()
    return fields


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True))


def _cmd_graph_init(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.init_graph(graph_root)
    print(f"Initialized graph at {graph_root}")
    return 0


def _cmd_graph_new(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    node_id = kaizen_graph.new_node(
        graph_root, args.type, args.title, _parse_fields(args.field),
        args.related or [], args.domain,
    )
    node_path = graph_root / "nodes" / node_id.split("-")[0] / f"{node_id}.md"
    print(f"Created {node_id} at {node_path.as_posix()}")
    return 0


def _cmd_graph_get(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    _print_json(kaizen_graph.get_node(graph_root, args.id))
    return 0


def _cmd_graph_update(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.update_node(graph_root, args.id, _parse_fields(args.field), args.status)
    print(f"Updated {args.id}")
    return 0


def _cmd_graph_remove(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.remove_node(graph_root, args.id)
    print(f"Removed {args.id}")
    return 0


def _cmd_graph_deprecate(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.deprecate_node(graph_root, args.id, args.superseded_by)
    print(f"Deprecated {args.id}" + (f" (superseded by {args.superseded_by})" if args.superseded_by else ""))
    return 0


def _cmd_graph_link(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.link(graph_root, args.id_a, args.id_b)
    print(f"Linked {args.id_a} <-> {args.id_b}")
    return 0


def _cmd_graph_unlink(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.unlink(graph_root, args.id_a, args.id_b)
    print(f"Unlinked {args.id_a} <-> {args.id_b}")
    return 0


def _cmd_graph_query(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    results = kaizen_graph.query(graph_root, args.type, args.domain, args.status, args.semantic)
    _print_json(results)
    return 0


def _cmd_graph_context(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    _print_json(kaizen_graph.context(graph_root, args.id))
    return 0


def _cmd_graph_reindex(args) -> int:
    graph_root = Path(args.path or DEFAULT_GRAPH_PATH)
    kaizen_graph.reindex(graph_root)
    print(f"Reindexed {graph_root}")
    return 0


def _cmd_run_init(args) -> int:
    runs_root = Path(args.path or DEFAULT_RUNS_PATH)
    probe_id = args.id or kaizen_run._slugify(args.target)
    already_existed = (runs_root / probe_id / "run.yaml").is_file()
    run_id = kaizen_run.init_run(runs_root, args.target, args.id)
    if already_existed:
        print(f"Run {run_id} already exists at {runs_root / run_id}")
    else:
        print(f"Initialized run {run_id} at {runs_root / run_id}")
    return 0


def _cmd_run_advance(args) -> int:
    runs_root = Path(args.path or DEFAULT_RUNS_PATH)
    blocking = [q.strip() for q in args.blocking.split(";") if q.strip()] if args.blocking else []
    kaizen_run.advance(runs_root, args.id, args.stage, args.step, args.role, args.result, blocking)
    print(f"Advanced {args.id}: stage={args.stage} step={args.step} result={args.result}")
    return 0


def _cmd_run_status(args) -> int:
    runs_root = Path(args.path or DEFAULT_RUNS_PATH)
    _print_json(kaizen_run.status(runs_root, args.id))
    return 0


def _cmd_run_link_nodes(args) -> int:
    runs_root = Path(args.path or DEFAULT_RUNS_PATH)
    kaizen_run.link_nodes(runs_root, args.id, args.created or [], args.updated or [])
    print(f"Linked nodes into {args.id}: created={args.created or []} updated={args.updated or []}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kaizen")
    subparsers = parser.add_subparsers(dest="group", required=True)

    graph = subparsers.add_parser("graph", help="Graph-native knowledge layer")
    graph.add_argument("--path", help=f"Graph root (default: {DEFAULT_GRAPH_PATH})")
    graph_sub = graph.add_subparsers(dest="verb", required=True)

    p = graph_sub.add_parser("init")
    p.set_defaults(func=_cmd_graph_init)

    p = graph_sub.add_parser("new")
    p.add_argument("type")
    p.add_argument("--title", required=True)
    p.add_argument("--domain", default="")
    p.add_argument("--field", action="append", default=[])
    p.add_argument("--related", nargs="*", default=[])
    p.set_defaults(func=_cmd_graph_new)

    p = graph_sub.add_parser("get")
    p.add_argument("id")
    p.set_defaults(func=_cmd_graph_get)

    p = graph_sub.add_parser("update")
    p.add_argument("id")
    p.add_argument("--field", action="append", default=[])
    p.add_argument("--status", default=None)
    p.set_defaults(func=_cmd_graph_update)

    p = graph_sub.add_parser("remove")
    p.add_argument("id")
    p.set_defaults(func=_cmd_graph_remove)

    p = graph_sub.add_parser("deprecate")
    p.add_argument("id")
    p.add_argument("--superseded-by", dest="superseded_by", default=None)
    p.set_defaults(func=_cmd_graph_deprecate)

    p = graph_sub.add_parser("link")
    p.add_argument("id_a")
    p.add_argument("id_b")
    p.set_defaults(func=_cmd_graph_link)

    p = graph_sub.add_parser("unlink")
    p.add_argument("id_a")
    p.add_argument("id_b")
    p.set_defaults(func=_cmd_graph_unlink)

    p = graph_sub.add_parser("query")
    p.add_argument("--type", default=None)
    p.add_argument("--domain", default=None)
    p.add_argument("--status", default=None)
    p.add_argument("--semantic", default=None)
    p.set_defaults(func=_cmd_graph_query)

    p = graph_sub.add_parser("context")
    p.add_argument("id")
    p.set_defaults(func=_cmd_graph_context)

    p = graph_sub.add_parser("reindex")
    p.set_defaults(func=_cmd_graph_reindex)

    run = subparsers.add_parser("run", help="Delivery run workspaces")
    run.add_argument("--path", help=f"Runs root (default: {DEFAULT_RUNS_PATH})")
    run_sub = run.add_subparsers(dest="verb", required=True)

    p = run_sub.add_parser("init")
    p.add_argument("target")
    p.add_argument("--id", default=None)
    p.set_defaults(func=_cmd_run_init)

    p = run_sub.add_parser("advance")
    p.add_argument("id")
    p.add_argument("--stage", required=True)
    p.add_argument("--step", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--result", required=True)
    p.add_argument("--blocking", default="")
    p.set_defaults(func=_cmd_run_advance)

    p = run_sub.add_parser("status")
    p.add_argument("id", nargs="?", default=None)
    p.set_defaults(func=_cmd_run_status)

    p = run_sub.add_parser("link-nodes")
    p.add_argument("id")
    p.add_argument("--created", nargs="*", default=[])
    p.add_argument("--updated", nargs="*", default=[])
    p.set_defaults(func=_cmd_run_link_nodes)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"kaizen: {exc}", file=sys.stderr)
        return 1


def _selftest():
    """Run with `python kaizen.py --selftest`. End-to-end smoke test over a
    temp dir, exercising the CLI dispatcher itself (not just the library
    modules kaizen_graph.py/kaizen_run.py already selftest on their own)."""
    import io
    import shutil
    import tempfile
    from contextlib import redirect_stdout

    tmp = Path(tempfile.mkdtemp(prefix="kaizen_cli_selftest_"))
    cwd = os.getcwd()
    try:
        os.chdir(tmp)

        def run(argv):
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = main(argv)
            return code, buf.getvalue()

        code, out = run(["graph", "init"])
        assert code == 0, out
        assert Path(".kaizen/graph/index.json").is_file()

        code, out = run(["graph", "new", "business-rule", "--title", "Refunds need approval",
                          "--domain", "checkout", "--field", "statement=Refunds over $500 need approval."])
        assert code == 0, out
        assert "Created BR-0001" in out

        code, out = run(["graph", "get", "BR-0001"])
        assert code == 0
        assert json.loads(out)["type"] == "BR"

        code, out = run(["graph", "new", "adr", "--title", "Use graph nodes", "--field", "context=x"])
        assert code == 0
        assert "Created ADR-0001" in out

        code, out = run(["graph", "link", "BR-0001", "ADR-0001"])
        assert code == 0

        code, out = run(["graph", "reindex"])
        assert code == 0

        code, out = run(["graph", "context", "BR-0001"])
        assert code == 0
        bundle = json.loads(out)
        assert any(n["id"] == "ADR-0001" for n in bundle.get("why", []))

        code, out = run(["graph", "query", "--type", "BR"])
        assert code == 0
        assert json.loads(out)[0]["id"] == "BR-0001"

        code, out = run(["graph", "update", "BR-0001", "--field", "notes=.kaizen/runs/x/notes.md"])
        assert code == 1

        code, out = run(["run", "init", "Add CSV export"])
        assert code == 0
        assert "Initialized run" in out

        code, out = run(["run", "init", "Add CSV export"])
        assert code == 0
        assert "already exists" in out

        code, out = run(["run", "advance", "add-csv-export", "--stage", "planning",
                          "--step", "draft", "--role", "solution-architect", "--result", "pass"])
        assert code == 0

        code, out = run(["run", "status", "add-csv-export"])
        assert code == 0
        assert json.loads(out)["add-csv-export"]["stage"] == "planning"

        code, out = run(["run", "link-nodes", "add-csv-export", "--created", "FR-0001"])
        assert code == 0

        code, out = run(["graph", "get", "NOPE-9999"])
        assert code == 1

        print("kaizen.py: selftest OK")
    finally:
        os.chdir(cwd)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        sys.exit(main())
