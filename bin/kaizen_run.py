#!/usr/bin/env python3
"""Run-workspace lifecycle: `.kaizen/runs/<run-id>/` scaffold, `run.yaml`,
append-only `journal.md`, and the discovery `manifest.yaml` that records
which graph node ids a run created/updated (see
`skills/delivery-governance/delivery-governance.md`).

Imports its YAML-block parser/renderer from kaizen_graph.py rather than
writing a second one -- same underscore-filename import pattern as this
repository's own bin/approve-push.py -> bin/push_approval.py.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaizen_graph import parse_yaml_block, render_yaml_block  # noqa: E402

RUN_YAML_KEY_ORDER = ["stage", "step", "role", "result", "blocking_questions", "last_updated"]
MANIFEST_KEY_ORDER = ["created", "updated"]

SLUG_RE = re.compile(r"[^a-z0-9]+")

SUBDIRS = [
    "discovery",
    "planning",
    "design", "design/diagrams",
    "implementation", "implementation/evidence",
    "verification", "verification/evidence",
    "acceptance", "acceptance/evidence",
]


def _slugify(target: str) -> str:
    slug = SLUG_RE.sub("-", target.strip().lower()).strip("-")
    return slug[:60] or "run"


def _run_dir(runs_root: Path, run_id: str) -> Path:
    return runs_root / run_id


def _read_yaml_file(path: Path) -> dict:
    if not path.is_file():
        return {}
    return parse_yaml_block(path.read_text(encoding="utf-8"))


def _write_yaml_file(path: Path, fields: dict, key_order: list) -> None:
    path.write_text(render_yaml_block(fields, key_order) + "\n", encoding="utf-8")


def init_run(runs_root: Path, target: str, run_id: str | None = None) -> str:
    """Scaffolds a new run workspace. Idempotent: if the run already exists,
    makes no change and returns its existing id -- the caller (kaizen.py)
    is responsible for reporting that as an already-exists status rather
    than silently re-scaffolding over in-progress work."""
    slug = run_id or _slugify(target)
    run_dir = _run_dir(runs_root, slug)
    if run_dir.is_dir():
        return slug

    for sub in SUBDIRS:
        (run_dir / sub).mkdir(parents=True, exist_ok=True)

    _write_yaml_file(run_dir / "run.yaml", {
        "stage": "", "step": "", "role": "", "result": "",
        "blocking_questions": [], "last_updated": date.today().isoformat(),
    }, RUN_YAML_KEY_ORDER)

    (run_dir / "journal.md").write_text(f"# Run journal: {slug}\n\nTarget: {target}\n\n", encoding="utf-8")
    (run_dir / "discovery" / "notes.md").write_text("", encoding="utf-8")
    _write_yaml_file(run_dir / "discovery" / "manifest.yaml", {"created": [], "updated": []}, MANIFEST_KEY_ORDER)
    return slug


def advance(runs_root: Path, run_id: str, stage: str, step: str, role: str,
            result: str, blocking: list | None = None) -> None:
    run_dir = _run_dir(runs_root, run_id)
    if not run_dir.is_dir():
        raise FileNotFoundError(f"No such run: {run_id} (expected at {run_dir})")

    _write_yaml_file(run_dir / "run.yaml", {
        "stage": stage, "step": step, "role": role, "result": result,
        "blocking_questions": list(blocking or []),
        "last_updated": date.today().isoformat(),
    }, RUN_YAML_KEY_ORDER)

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    blocking_text = "; ".join(blocking or []) or "none"
    with open(run_dir / "journal.md", "a", encoding="utf-8") as f:
        f.write(f"- {timestamp} stage={stage} step={step} role={role} result={result} blocking={blocking_text}\n")


def status(runs_root: Path, run_id: str | None = None) -> dict:
    if run_id:
        run_dir = _run_dir(runs_root, run_id)
        if not run_dir.is_dir():
            raise FileNotFoundError(f"No such run: {run_id} (expected at {run_dir})")
        return {run_id: _read_yaml_file(run_dir / "run.yaml")}

    if not runs_root.is_dir():
        return {}
    result = {}
    for run_dir in sorted(runs_root.iterdir()):
        run_yaml = run_dir / "run.yaml"
        if run_dir.is_dir() and run_yaml.is_file():
            result[run_dir.name] = _read_yaml_file(run_yaml)
    return result


def link_nodes(runs_root: Path, run_id: str, created: list | None, updated: list | None) -> None:
    """Merges the given created/updated node ids into the run's discovery
    manifest (does not replace it) -- link-nodes is expected to be called
    at more than one checkpoint over a run's life, and an earlier
    checkpoint's ids must survive a later checkpoint's own call."""
    run_dir = _run_dir(runs_root, run_id)
    if not run_dir.is_dir():
        raise FileNotFoundError(f"No such run: {run_id} (expected at {run_dir})")

    manifest_path = run_dir / "discovery" / "manifest.yaml"
    manifest = _read_yaml_file(manifest_path) or {"created": [], "updated": []}
    existing_created = manifest.get("created") or []
    existing_updated = manifest.get("updated") or []

    for node_id in (created or []):
        if node_id not in existing_created:
            existing_created.append(node_id)
    for node_id in (updated or []):
        if node_id not in existing_updated:
            existing_updated.append(node_id)

    _write_yaml_file(manifest_path, {"created": existing_created, "updated": existing_updated}, MANIFEST_KEY_ORDER)


def _selftest():
    """Run with `python kaizen_run.py --selftest`."""
    import shutil
    import tempfile

    tmp = Path(tempfile.mkdtemp(prefix="kaizen_run_selftest_"))
    try:
        runs_root = tmp / "runs"
        run_id = init_run(runs_root, "Add CSV export to the invoices list")
        assert run_id == "add-csv-export-to-the-invoices-list"
        run_dir = runs_root / run_id
        for sub in SUBDIRS:
            assert (run_dir / sub).is_dir()
        assert (run_dir / "run.yaml").is_file()
        assert (run_dir / "journal.md").is_file()

        again = init_run(runs_root, "Add CSV export to the invoices list")
        assert again == run_id

        advance(runs_root, run_id, "planning", "draft_execplan", "solution-architect", "pass", [])
        state = status(runs_root, run_id)
        assert state[run_id]["stage"] == "planning"
        assert "draft_execplan" in (run_dir / "journal.md").read_text(encoding="utf-8")

        advance(runs_root, run_id, "planning", "review", "delivery-lead", "blocked", ["Which export format?"])
        state = status(runs_root, run_id)
        assert state[run_id]["blocking_questions"] == ["Which export format?"]

        link_nodes(runs_root, run_id, created=["FR-0001"], updated=[])
        link_nodes(runs_root, run_id, created=["FR-0002"], updated=["BR-0001"])
        manifest = _read_yaml_file(run_dir / "discovery" / "manifest.yaml")
        assert manifest["created"] == ["FR-0001", "FR-0002"]
        assert manifest["updated"] == ["BR-0001"]

        all_status = status(runs_root)
        assert run_id in all_status

        try:
            status(runs_root, "no-such-run")
            raise AssertionError("expected FileNotFoundError")
        except FileNotFoundError:
            pass

        print("kaizen_run.py: selftest OK")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print("kaizen_run.py is a library module -- invoke via bin/kaizen.py run <verb>.")
