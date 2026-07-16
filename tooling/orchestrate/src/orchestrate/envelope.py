"""Mission-envelope assembly for a single step run."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from .adapters.base import Envelope
from .checkpoint import render_status_block
from .crossref import _competency_filename
from .loader import effective_step, resolve

if TYPE_CHECKING:
    from .checkpoint import TargetState
    from .loader import Rulebook

SCHEMA_PATH = Path(__file__).parent / "schemas" / "node-result.schema.json"

ALLOWED_TOOLS = ["Read", "Grep", "Glob", "Write", "Edit"]


def _build_system_prompt(rb: "Rulebook", role_id: str, role_data: dict) -> str:
    lines = [
        f"# Role: {role_data.get('display_name', role_id)}",
        "",
        "Owns:",
        *[f"- {o}" for o in role_data.get("owns", [])],
        "",
        "Must not own:",
        *[f"- {o}" for o in role_data.get("must_not_own", [])],
        "",
        "Stop conditions:",
        *[f"- {o}" for o in role_data.get("stop_conditions", [])],
        "",
        "Required evidence:",
        *[f"- {o}" for o in role_data.get("required_evidence", [])],
    ]
    for comp in role_data.get("competencies", []):
        fname = _competency_filename(comp)
        path = rb.root / "competencies" / fname
        lines.append("")
        lines.append(f"--- source: competencies/{fname} ---")
        if path.is_file():
            lines.append(path.read_text(encoding="utf-8-sig"))
        else:
            lines.append(f"(competency file missing: competencies/{fname})")
    return "\n".join(lines) + "\n"


def _build_user_prompt(
    rb: "Rulebook",
    state: "TargetState",
    stage_data: dict,
    step: dict,
    process_id: str,
    process_data: dict,
    target_dir: Path,
    result_path: Path,
) -> str:
    status_block_text = (
        render_status_block(state.readme) if state.readme is not None else "(no README '## Status' block present yet)"
    )
    gate = step.get("gate", {})

    lines = [
        "# Mission: execute one step",
        f"Target: {target_dir}",
        f"Process: {process_id} — {process_data.get('purpose', '')}",
        "Current status block (authoritative, do not edit it):",
        status_block_text.rstrip("\n"),
        "",
        "## Step contract",
        f"Stage: {stage_data.get('id')} — {stage_data.get('purpose', '')}",
        f"Step: {step.get('id')}   Action: {step.get('action')}",
    ]
    if step.get("applicability"):
        lines.append(step["applicability"])
    lines += [
        f"Required inputs (locate these yourself under the target; ask via blocking_questions if missing): {step.get('required_inputs', [])}",
        f"Required outputs (produce exactly these, no more): {step.get('required_outputs', [])}",
    ]
    if step.get("security_checks"):
        lines.append(f"Security checks (when present, each needs an evidence line): {step['security_checks']}")
    lines.append(
        f"Gate: minimum self-score to pass is {gate.get('minimum_score')}/100 (preferred {gate.get('preferred_score')})."
    )

    stage_manifest_entry = next((s for s in rb.stage_manifest.get("stages", []) if s["id"] == stage_data.get("id")), None)
    playbook_path = resolve(rb.root, stage_manifest_entry["playbook"]) if stage_manifest_entry else None
    if playbook_path is not None and playbook_path.is_file():
        lines += [
            "",
            "## Judgment appendix (stage playbook)",
            f"--- source: playbooks/{playbook_path.name} ---",
            playbook_path.read_text(encoding="utf-8-sig").rstrip("\n"),
        ]
    else:
        print(f"notice: stage playbook missing for stage '{stage_data.get('id')}' — judgment appendix omitted", file=sys.stderr)

    schema_inline = json.dumps(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")), indent=2)
    lines += [
        "",
        "## Rules",
        '- Do not edit the "## Status" section of any README and do not create or edit process-state.yaml — the conductor owns state.',
        "- Do not expand scope beyond this step's required outputs; record anything else as open_questions.",
        "- Be honest in self_score; a deterministic gate re-checks your claimed outputs on disk.",
        "",
        "## Answer sheet (mandatory final action)",
        f"Write valid JSON matching this schema to exactly: {result_path}",
        schema_inline,
    ]
    return "\n".join(lines) + "\n"


def build_envelope(rb: "Rulebook", state: "TargetState", target_dir: Path, run_dir: Path) -> Envelope:
    current = state.process_state["current"]
    stage_id, step_id, role_id = current["stage"], current["step"], current["role"]
    step = effective_step(rb, stage_id, step_id)
    stage_data = rb.stages[stage_id]
    role_data = rb.roles[role_id]
    process_id = state.process_state["process"]["id"]
    process_data = rb.processes[process_id]

    result_path = Path(run_dir) / "result.json"
    system_prompt = _build_system_prompt(rb, role_id, role_data)
    user_prompt = _build_user_prompt(
        rb, state, stage_data, step, process_id, process_data, target_dir, result_path
    )

    return Envelope(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        cwd=Path(target_dir),
        allowed_tools=ALLOWED_TOOLS,
        add_dirs=[Path(run_dir)],
        result_path=result_path,
    )
