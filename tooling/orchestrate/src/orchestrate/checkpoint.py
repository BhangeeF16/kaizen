"""State checkpointer: README `## Status` block + process-state.yaml, read/write atomically."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).parent / "schemas" / "process-state.schema.json"

_STATUS_HEADING_RE = re.compile(r"^## Status\s*$", re.MULTILINE)
_NEXT_HEADING_RE = re.compile(r"^## ", re.MULTILINE)
_FIELD_LABELS = ["Stage", "Step", "Role", "Result", "Blocking Questions", "Last Updated"]


@dataclass
class StatusBlock:
    stage: str
    step: str
    role: str
    result: str
    blocking_questions: list = field(default_factory=list)
    last_updated: str = ""
    prose: str = ""


@dataclass
class TargetState:
    target_dir: Path
    readme: StatusBlock | None
    process_state: dict | None
    drift: list = field(default_factory=list)


def _process_state_schema() -> dict:
    with open(SCHEMA_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def validate_process_state(data: dict) -> list[str]:
    validator = Draft202012Validator(_process_state_schema())
    return [f"{'/'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message}" for e in validator.iter_errors(data)]


def _find_status_span(text: str) -> tuple[int, int] | None:
    m = _STATUS_HEADING_RE.search(text)
    if not m:
        return None
    start = m.start()
    next_m = _NEXT_HEADING_RE.search(text, m.end())
    end = next_m.start() if next_m else len(text)
    return start, end


def parse_status_block(readme_text: str) -> StatusBlock | None:
    span = _find_status_span(readme_text)
    if span is None:
        return None
    section = readme_text[span[0] : span[1]]

    def _field(label: str) -> str | None:
        m = re.search(rf"- \*\*{re.escape(label)}:\*\* (.+)", section)
        return m.group(1).strip() if m else None

    stage, step, role, result, last_updated = (
        _field("Stage"),
        _field("Step"),
        _field("Role"),
        _field("Result"),
        _field("Last Updated"),
    )
    if not all([stage, step, role, result]):
        return None

    bq_raw = _field("Blocking Questions")
    blocking_questions = yaml.safe_load(bq_raw) if bq_raw else []

    lu_match = re.search(r"- \*\*Last Updated:\*\* .+\n", section)
    prose = section[lu_match.end() :].strip() if lu_match else ""

    return StatusBlock(
        stage=stage,
        step=step,
        role=role,
        result=result,
        blocking_questions=blocking_questions or [],
        last_updated=last_updated or "",
        prose=prose,
    )


def render_status_block(status: StatusBlock) -> str:
    bq = json.dumps(status.blocking_questions)
    lines = [
        "## Status",
        "",
        f"- **Stage:** {status.stage}",
        f"- **Step:** {status.step}",
        f"- **Role:** {status.role}",
        f"- **Result:** {status.result}",
        f"- **Blocking Questions:** {bq}",
        f"- **Last Updated:** {status.last_updated}",
    ]
    if status.prose:
        lines += ["", status.prose]
    return "\n".join(lines) + "\n"


def _splice_status_section(readme_text: str, rendered: str) -> str:
    span = _find_status_span(readme_text)
    if span is None:
        if not readme_text:
            return rendered
        sep = "" if readme_text.endswith("\n\n") else ("\n" if readme_text.endswith("\n") else "\n\n")
        return readme_text + sep + rendered
    start, end = span
    trailer = readme_text[end:]
    if trailer and not rendered.endswith("\n\n"):
        rendered = rendered + "\n"
    return readme_text[:start] + rendered + trailer


def _load_yaml(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def read_state(target_dir: Path) -> TargetState:
    target_dir = Path(target_dir)
    readme_path = target_dir / "README.md"
    readme_status = None
    if readme_path.is_file():
        readme_status = parse_status_block(readme_path.read_text(encoding="utf-8-sig"))

    state_path = target_dir / "process-state.yaml"
    process_state = None
    drift: list[str] = []
    if state_path.is_file():
        process_state = _load_yaml(state_path)
        schema_errors = validate_process_state(process_state)
        drift.extend(f"process-state.yaml schema violation: {e}" for e in schema_errors)

    if readme_status is not None and process_state is not None:
        current = process_state.get("current", {})
        for field_name in ("stage", "step", "role"):
            if current.get(field_name) != getattr(readme_status, field_name):
                drift.append(
                    f"{field_name}: readme={getattr(readme_status, field_name)!r} process-state={current.get(field_name)!r}"
                )
        last_result = (process_state.get("last_transition") or {}).get("result")
        if last_result != readme_status.result:
            drift.append(f"result: readme={readme_status.result!r} process-state={last_result!r}")

    return TargetState(target_dir=target_dir, readme=readme_status, process_state=process_state, drift=drift)


def _atomic_write(path: Path, text: str) -> None:
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp_path, path)


def write_state(target_dir: Path, process_state: dict, status: StatusBlock, note: str | None = None) -> None:
    target_dir = Path(target_dir)
    schema_errors = validate_process_state(process_state)
    if schema_errors:
        raise ValueError("process-state.yaml would fail schema validation: " + "; ".join(schema_errors))

    if note is not None:
        status.prose = note

    state_path = target_dir / "process-state.yaml"
    readme_path = target_dir / "README.md"

    state_text = yaml.safe_dump(process_state, sort_keys=False)
    _atomic_write(state_path, state_text)

    existing_readme = readme_path.read_text(encoding="utf-8-sig") if readme_path.is_file() else ""
    rendered = render_status_block(status)
    new_readme = _splice_status_section(existing_readme, rendered)
    _atomic_write(readme_path, new_readme)
