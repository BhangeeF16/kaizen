"""Shared shape/location/validation logic for a blind-re-score record.

Used by two callers that must never define this record's shape or location
differently from each other:

  - `gate-orchestrate-transition.py` (a PreToolUse hook) — reads and
    validates a record; never writes one.
  - `record-blind-rescore.py` (a small CLI, run by hand or by an
    orchestrating session after the real blind re-score practice) — writes
    a record, through the same validation this module applies on read, so a
    record it produces can never itself fail the hook's own check.

Leading underscore in the filename: this is a shared library module, not a
hook entrypoint or a script meant to be run directly (see `bin/README.md`).

Record shape follows `competencies/delivery-governance.md`'s "Blind
Re-Score" section's own worked example: a numeric score, a transition
decision, a residual risk statement, and the evidence each was based on —
the same four things that section says a future reader must be able to
audit "without re-doing the exercise."

Location: `<target_dir>/blind-rescore--<stage>--<step>.yaml`, one file per
(target, stage, step) triple, sitting directly alongside that target's
`README.md` / `process-state.yaml` / other step evidence — "alongside
whatever evidence the original step produced," per the ExecPlan's own
candidate — with a fixed, deterministic filename the hook can check for
without any dynamic-filename guessing (the same weakness the ExecPlan
explicitly flags in `gates.py`'s pre-existing `_looks_like_file` heuristic
and says not to inherit here).
"""

from __future__ import annotations

import datetime
import os
import re
from pathlib import Path

import yaml

REQUIRED_FIELDS = ("score", "transition_decision", "residual_risk_statement", "evidence")

_SAFE_SEGMENT_RE = re.compile(r"[^A-Za-z0-9_.-]+")


def _safe_segment(value: str) -> str:
    """Turn a stage/step id into a filesystem-safe filename segment."""
    cleaned = _SAFE_SEGMENT_RE.sub("-", (value or "").strip())
    return cleaned or "unknown"


def record_path(target_dir: Path, stage_id: str, step_id: str) -> Path:
    filename = f"blind-rescore--{_safe_segment(stage_id)}--{_safe_segment(step_id)}.yaml"
    return Path(target_dir) / filename


def load_record(target_dir: Path, stage_id: str, step_id: str):
    """Returns (record_dict_or_None, path, problems). `problems` is a list of
    human-readable strings; non-empty exactly when record is None."""
    path = record_path(target_dir, stage_id, step_id)
    if not path.is_file():
        return None, path, [f"no blind-re-score record found at {path}"]

    try:
        raw = path.read_text(encoding="utf-8-sig")
        data = yaml.safe_load(raw)
    except (OSError, yaml.YAMLError) as exc:
        return None, path, [f"blind-re-score record at {path} could not be read/parsed: {exc}"]

    if not isinstance(data, dict):
        return None, path, [f"blind-re-score record at {path} must be a YAML mapping, got {type(data).__name__}"]

    problems = [f"missing or empty required field '{f}'" for f in REQUIRED_FIELDS if not data.get(f)]
    if "score" in data and data.get("score") is not None and not isinstance(data["score"], int):
        problems.append("'score' must be an integer")
    if "evidence" in data and data.get("evidence") is not None and not isinstance(data["evidence"], list):
        problems.append("'evidence' must be a list")

    if problems:
        return None, path, [f"blind-re-score record at {path} is incomplete: " + "; ".join(problems)]

    return data, path, []


def build_record(
    *,
    target_dir: Path,
    stage_id: str,
    step_id: str,
    score: int,
    transition_decision: str,
    residual_risk_statement: str,
    evidence: list,
    reviewer_role: str = "code_reviewer",
    scorer_role: str = "team_lead",
    findings_summary: str = "",
    recorded_by: str = "",
) -> dict:
    return {
        "target": str(target_dir),
        "stage": stage_id,
        "step": step_id,
        "score": score,
        "transition_decision": transition_decision,
        "residual_risk_statement": residual_risk_statement,
        "evidence": list(evidence),
        "reviewer_role": reviewer_role,
        "scorer_role": scorer_role,
        "findings_summary": findings_summary,
        "recorded_by": recorded_by,
        "recorded_at": datetime.datetime.now().astimezone().isoformat(),
    }


def write_record(target_dir: Path, stage_id: str, step_id: str, record: dict) -> Path:
    path = record_path(target_dir, stage_id, step_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(yaml.safe_dump(record, sort_keys=False))
    os.replace(tmp_path, path)
    return path
