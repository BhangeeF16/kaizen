from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from .checkpoint import StatusBlock, read_state, write_state
from .crossref import crossref
from .journal import append as journal_append
from .journal import default_journal_path
from .loader import find_root, load_rulebook
from .transitions import Refusal, plan_transition


def _root(args: argparse.Namespace) -> Path:
    return Path(args.root).resolve() if args.root else find_root()


def _lint(args: argparse.Namespace) -> int:
    root = _root(args)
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


def _state_to_dict(ts) -> dict:
    return {
        "target": str(ts.target_dir),
        "readme": None
        if ts.readme is None
        else {
            "stage": ts.readme.stage,
            "step": ts.readme.step,
            "role": ts.readme.role,
            "result": ts.readme.result,
            "blocking_questions": ts.readme.blocking_questions,
            "last_updated": ts.readme.last_updated,
        },
        "process_state": ts.process_state,
        "drift": ts.drift,
    }


def _state_show(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    ts = read_state(target)
    if args.json:
        print(json.dumps(_state_to_dict(ts), indent=2))
        return 0

    print(f"Target: {target}")
    if ts.readme is None:
        print("README '## Status' block: absent")
    else:
        r = ts.readme
        print(
            f"README '## Status': stage={r.stage} step={r.step} role={r.role} result={r.result} "
            f"blocking_questions={r.blocking_questions} last_updated={r.last_updated}"
        )
    if ts.process_state is None:
        print("process-state.yaml: absent (uninitialized)")
    else:
        c = ts.process_state.get("current", {})
        lt = ts.process_state.get("last_transition", {})
        print(
            f"process-state.yaml: status={ts.process_state.get('status')} stage={c.get('stage')} "
            f"step={c.get('step')} role={c.get('role')} last_result={lt.get('result')}"
        )
    print("Drift: none" if not ts.drift else "Drift:\n  " + "\n  ".join(ts.drift))
    return 0


def _state_check(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    ts = read_state(target)
    if ts.process_state is None:
        msg = "uninitialized"
        if ts.readme is not None:
            msg += ", README Status present"
        if args.json:
            print(json.dumps({"status": msg}))
        else:
            print(msg)
        return 3
    if ts.drift:
        if args.json:
            print(json.dumps({"status": "drift", "drift": ts.drift}))
        else:
            print("drift detected:\n  " + "\n  ".join(ts.drift))
        return 2
    if args.json:
        print(json.dumps({"status": "clean"}))
    else:
        print("clean")
    return 0


def _init(args: argparse.Namespace) -> int:
    root = _root(args)
    rb, _ = load_rulebook(root)
    target = Path(args.target).resolve()
    state_path = target / "process-state.yaml"
    if state_path.is_file():
        print(f"refused: process-state.yaml already exists at {state_path}")
        return 1

    process = rb.processes.get(args.process)
    if process is None:
        print(f"refused: process '{args.process}' is not declared in the rulebook")
        return 1

    target.mkdir(parents=True, exist_ok=True)
    ts = read_state(target)
    today = datetime.date.today().isoformat()

    if ts.readme is not None:
        stage, step, role, result = ts.readme.stage, ts.readme.step, ts.readme.role, ts.readme.result
        prose = ts.readme.prose
    else:
        entry = process["entry"]
        stage, step = entry["stage"], entry["step"]
        step_data = next(s for s in rb.stages[stage]["steps"] if s["id"] == step)
        role = step_data["role"]
        result = "not_started"
        prose = ""

    process_state = {
        "target": {"type": args.type, "id": args.id},
        "process": {"id": args.process, "manifest": "$root/manifests/process.manifest.yaml"},
        "status": "in_progress",
        "current": {"stage": stage, "step": step, "role": role},
        "last_transition": {"result": result, "evidence": []},
        "blocking_questions": [],
        "assumptions": [],
        "risks": [],
        "updated_at": today,
    }
    status_block = StatusBlock(
        stage=stage,
        step=step,
        role=role,
        result=result,
        blocking_questions=[],
        last_updated=today,
        prose=prose,
    )
    write_state(target, process_state, status_block)
    journal_append(
        default_journal_path(),
        {
            "ts": datetime.datetime.now().astimezone().isoformat(),
            "event": "init",
            "target": str(target),
            "process": args.process,
            "to": {"stage": stage, "step": step, "role": role},
            "actor": "human",
        },
    )
    print(f"initialized {target} at {stage}/{step} ({role})")
    return 0


def _transition(args: argparse.Namespace) -> int:
    root = _root(args)
    rb, _ = load_rulebook(root)
    target = Path(args.target).resolve()
    ts = read_state(target)

    try:
        planned = plan_transition(
            rb,
            ts,
            args.result,
            evidence=args.evidence or [],
            score=args.score,
            question=args.question,
            answers=args.answers,
        )
    except Refusal as exc:
        print(f"refused: {exc.reason}")
        return 1

    if planned.no_op:
        print("no-op: transition already applied")
        return 0

    today = datetime.date.today().isoformat()
    process_state = dict(ts.process_state)
    process_state["current"] = {"stage": planned.to_stage, "step": planned.to_step, "role": planned.to_role}
    process_state["status"] = planned.new_status
    process_state["last_transition"] = {"result": args.result, "evidence": args.evidence or []}
    process_state["blocking_questions"] = planned.blocking_questions
    process_state["updated_at"] = today

    base_prose = ts.readme.prose if ts.readme else ""
    status_block = StatusBlock(
        stage=planned.to_stage,
        step=planned.to_step,
        role=planned.to_role,
        result=args.result,
        blocking_questions=planned.blocking_questions,
        last_updated=today,
        prose=base_prose,
    )
    write_state(target, process_state, status_block, note=args.note)

    record = dict(planned.journal_record)
    record["ts"] = datetime.datetime.now().astimezone().isoformat()
    record["actor"] = "human"
    journal_append(default_journal_path(), record)

    if args.json:
        print(json.dumps({"to": process_state["current"], "status": process_state["status"]}))
    else:
        dest = f"action={planned.action}" if planned.action else f"{planned.to_stage}/{planned.to_step}"
        print(f"accepted: {args.result} -> {dest} (status={planned.new_status})")
    return 0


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

    state = subparsers.add_parser("state", help="Read a target's state records.")
    state_sub = state.add_subparsers(dest="state_command", required=True)

    state_show = state_sub.add_parser("show", help="Print a target's README Status block and process-state.yaml.")
    state_show.add_argument("--target", required=True)
    state_show.add_argument("--json", action="store_true")
    state_show.set_defaults(func=_state_show)

    state_check = state_sub.add_parser("check", help="Check a target's state for drift.")
    state_check.add_argument("--target", required=True)
    state_check.add_argument("--json", action="store_true")
    state_check.set_defaults(func=_state_check)

    init = subparsers.add_parser("init", help="Initialize process-state.yaml for a target.")
    init.add_argument("--target", required=True)
    init.add_argument("--process", required=True)
    init.add_argument("--type", required=True)
    init.add_argument("--id", required=True)
    init.add_argument("--root", default=None)
    init.set_defaults(func=_init)

    transition = subparsers.add_parser("transition", help="Record a legal transition for a target.")
    transition.add_argument("--target", required=True)
    transition.add_argument("--result", required=True)
    transition.add_argument("--evidence", action="append", default=None)
    transition.add_argument("--note", default=None)
    transition.add_argument("--score", type=int, default=None)
    transition.add_argument("--question", default=None)
    transition.add_argument("--answers", default=None)
    transition.add_argument("--root", default=None)
    transition.add_argument("--json", action="store_true")
    transition.set_defaults(func=_transition)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
