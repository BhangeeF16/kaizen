"""Transition legality engine over the loaded rulebook."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .loader import effective_step

if TYPE_CHECKING:
    from .checkpoint import TargetState
    from .loader import Rulebook


class Refusal(Exception):
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


@dataclass
class PlannedTransition:
    to_stage: str | None
    to_step: str | None
    to_role: str | None
    action: str | None
    new_status: str
    journal_record: dict
    no_op: bool = False
    blocking_questions: list = field(default_factory=list)


_ADVANCING_KEYS = {"on_pass", "on_pass_with_risks"}


def plan_transition(
    rb: "Rulebook",
    state: "TargetState",
    result_key: str,
    evidence: list[str] | None = None,
    score: int | None = None,
    question: str | None = None,
    answers: str | None = None,
) -> PlannedTransition:
    evidence = evidence or []
    required_keys = set(rb.stage_manifest.get("required_transition_keys", []))
    if result_key not in required_keys:
        raise Refusal(f"'{result_key}' is not a declared transition key (expected one of {sorted(required_keys)})")

    if state.process_state is None:
        raise Refusal("target has no process-state.yaml — run 'orchestrate init' first")

    current = state.process_state.get("current", {})
    stage_id, step_id = current.get("stage"), current.get("step")
    stage_data = rb.stages.get(stage_id)
    if stage_data is None or step_id not in {s["id"] for s in stage_data.get("steps", [])}:
        raise Refusal(f"state names unknown step '{stage_id}/{step_id}' — run 'orchestrate lint' / fix state")

    blocking_questions = list(state.process_state.get("blocking_questions", []))

    step = effective_step(rb, stage_id, step_id)
    destination = step["transitions"].get(result_key)
    if destination is None:
        raise Refusal(f"step '{stage_id}/{step_id}' has no transition declared for '{result_key}'")

    if result_key in _ADVANCING_KEYS:
        if not evidence:
            raise Refusal(f"'{result_key}' requires at least one --evidence argument")
        if blocking_questions and not answers:
            raise Refusal(
                "blocking_questions is non-empty — resolve with --answers before an advancing transition"
            )

    note = answers if (blocking_questions and answers) else None
    if note is not None:
        blocking_questions = []

    to_stage = to_step = to_role = action = None
    new_status = state.process_state.get("status", "in_progress")

    if "stage" in destination:
        to_stage, to_step = destination["stage"], destination["step"]
        dest_stage_data = rb.stages.get(to_stage)
        if dest_stage_data is None:
            raise Refusal(f"transition destination stage '{to_stage}' does not exist")
        dest_step_data = next((s for s in dest_stage_data.get("steps", []) if s["id"] == to_step), None)
        if dest_step_data is None:
            raise Refusal(f"transition destination step '{to_step}' does not exist in stage '{to_stage}'")
        to_role = dest_step_data["role"]
        new_status = "in_progress"
    else:
        action = destination["action"]
        to_stage, to_step, to_role = stage_id, step_id, current.get("role")
        if action == "stop_for_manual_approval":
            new_status = "awaiting_approval"
        elif action == "ask_user_required_question":
            if not question:
                raise Refusal("'ask_user_required_question' requires --question")
            blocking_questions = blocking_questions + [question]
            new_status = "in_progress"

    last_transition = state.process_state.get("last_transition", {})
    no_op = (
        last_transition.get("result") == result_key
        and current.get("stage") == to_stage
        and current.get("step") == to_step
    )

    journal_record = {
        "event": "transition",
        "target": str(state.target_dir),
        "process": state.process_state.get("process", {}).get("id"),
        "from": {"stage": stage_id, "step": step_id, "role": current.get("role")},
        "result": result_key,
        "to": {"stage": to_stage, "step": to_step, "role": to_role} if action is None else {"action": action},
        "evidence": evidence,
        "score": score,
        "note": note,
    }

    return PlannedTransition(
        to_stage=to_stage,
        to_step=to_step,
        to_role=to_role,
        action=action,
        new_status=new_status,
        journal_record=journal_record,
        no_op=no_op,
        blocking_questions=blocking_questions,
    )
