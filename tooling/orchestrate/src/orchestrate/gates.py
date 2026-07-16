"""Deterministic gate evaluation of a node's answer sheet."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from .loader import effective_step

if TYPE_CHECKING:
    from .adapters.base import NodeResult
    from .checkpoint import TargetState
    from .loader import Rulebook

_FILE_LIKE_EXTENSIONS = (".md", ".yaml", ".yml")


@dataclass
class Verdict:
    result_key: str
    reasons: list = field(default_factory=list)
    recommended_argv: list = field(default_factory=list)


def _looks_like_file(text: str) -> bool:
    return any(ext in text for ext in _FILE_LIKE_EXTENSIONS) or "/" in text


_QUESTION_REQUIRING_KEYS = {"on_blocked", "on_material_unknown"}


def _recommended_argv(result_key: str, data: dict, target_dir: Path) -> list:
    argv = ["orchestrate", "transition", "--target", str(target_dir), "--result", result_key]
    for e in data.get("evidence", []):
        argv += ["--evidence", e]
    if data.get("self_score") is not None:
        argv += ["--score", str(data["self_score"])]
    if result_key in _QUESTION_REQUIRING_KEYS and data.get("blocking_questions"):
        argv += ["--question", " / ".join(data["blocking_questions"])]
    return argv


def evaluate(rb: "Rulebook", state: "TargetState", node: "NodeResult", target_dir: Path) -> Verdict:
    current = state.process_state["current"]
    step = effective_step(rb, current["stage"], current["step"])
    gate = step.get("gate", {})
    data = node.data
    target_dir = Path(target_dir)

    def verdict(result_key: str, reasons: list) -> Verdict:
        return Verdict(result_key=result_key, reasons=reasons, recommended_argv=_recommended_argv(result_key, data, target_dir))

    if data.get("blocking_questions"):
        return verdict("on_blocked", [f"node reported blocking question(s): {data['blocking_questions']}"])

    declared_paths = [o.get("path", "") for o in data.get("outputs", [])]
    missing = []
    asserted = []
    for req in step.get("required_outputs", []):
        if _looks_like_file(req):
            satisfied = any(
                (target_dir / p).is_file() and Path(p).name and Path(p).name in req for p in declared_paths
            )
            if not satisfied:
                missing.append(req)
        else:
            asserted.append(req)

    if missing:
        return verdict("on_missing_evidence", [f"missing required output: {m}" for m in missing])

    reasons = []
    if asserted:
        reasons.append("asserted, not file-checked: " + "; ".join(asserted))

    if step.get("security_checks") and not data.get("security_evidence"):
        reasons.append("security_checks declared but no security_evidence provided")
        return verdict("on_security_gap", reasons)

    score = data["self_score"]
    minimum = gate.get("minimum_score", 80)
    preferred = gate.get("preferred_score", 90)

    if score < minimum:
        reasons.append(f"self_score {score} < minimum_score {minimum}")
        return verdict("on_score_below_minimum", reasons)

    if score < preferred:
        reasons.append(f"self_score {score} is in the [{minimum}, {preferred}) risk band")
        return verdict("on_pass_with_risks", reasons)

    if data.get("result_claim") == "pass_with_risks":
        reasons.append(f"self_score {score} >= preferred_score {preferred} but node flagged pass_with_risks")
        return verdict("on_pass_with_risks", reasons)

    reasons.append(f"self_score {score} >= preferred_score {preferred}")
    return verdict("on_pass", reasons)
