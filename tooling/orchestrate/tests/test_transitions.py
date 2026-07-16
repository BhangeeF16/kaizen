from pathlib import Path

import pytest

from orchestrate.checkpoint import TargetState
from orchestrate.loader import load_rulebook
from orchestrate.transitions import Refusal, plan_transition

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "mini-rulebook"


def _rb():
    rb, findings = load_rulebook(FIXTURE_ROOT)
    assert not [f for f in findings if f.severity == "error"]
    return rb


def _state(current=None, result="not_started", blocking_questions=None):
    current = current or {"stage": "demo_stage", "step": "step_one", "role": "demo_role"}
    process_state = {
        "target": {"type": "demo_target", "id": "DEMO-0001"},
        "process": {"id": "demo", "manifest": "$root/manifests/process.manifest.yaml"},
        "status": "in_progress",
        "current": current,
        "last_transition": {"result": result, "evidence": []},
        "blocking_questions": blocking_questions or [],
        "assumptions": [],
        "risks": [],
        "updated_at": "2026-07-16",
    }
    return TargetState(target_dir=Path("/nonexistent"), readme=None, process_state=process_state, drift=[])


EXPECTED_DESTINATIONS = {
    "on_pass": {"stage": "demo_stage", "step": "step_two"},
    "on_pass_with_risks": {"stage": "demo_stage", "step": "step_two"},
    "on_score_below_minimum": {"stage": "demo_stage", "step": "step_one"},
    "on_failure": {"stage": "demo_stage", "step": "step_one"},
    "on_missing_evidence": {"stage": "demo_stage", "step": "step_one"},
    "on_security_gap": {"stage": "demo_stage", "step": "step_one"},
    "on_docs_drift": {"stage": "demo_stage", "step": "step_one"},
}
EXPECTED_ACTIONS = {
    "on_blocked": "ask_user_required_question",
    "on_material_unknown": "ask_user_required_question",
    "on_manual_approval_required": "stop_for_manual_approval",
}


@pytest.mark.parametrize("result_key,expected", EXPECTED_DESTINATIONS.items())
def test_legality_matrix_destinations(result_key, expected):
    rb = _rb()
    state = _state()
    evidence = ["demo evidence"] if result_key in ("on_pass", "on_pass_with_risks") else []
    planned = plan_transition(rb, state, result_key, evidence=evidence)
    assert planned.to_stage == expected["stage"]
    assert planned.to_step == expected["step"]
    assert planned.action is None


@pytest.mark.parametrize("result_key,expected_action", EXPECTED_ACTIONS.items())
def test_legality_matrix_actions(result_key, expected_action):
    rb = _rb()
    state = _state()
    question = "Who owns this?" if "question" in expected_action else None
    planned = plan_transition(rb, state, result_key, question=question)
    assert planned.action == expected_action


def test_refuse_unknown_result_key():
    rb = _rb()
    state = _state()
    with pytest.raises(Refusal):
        plan_transition(rb, state, "not_a_key")


def test_refuse_advancing_without_evidence():
    rb = _rb()
    state = _state()
    with pytest.raises(Refusal):
        plan_transition(rb, state, "on_pass")


def test_refuse_advancing_with_blocking_questions():
    rb = _rb()
    state = _state(blocking_questions=["unresolved question"])
    with pytest.raises(Refusal):
        plan_transition(rb, state, "on_pass", evidence=["demo evidence"])


def test_advancing_with_answers_clears_blocking_questions():
    rb = _rb()
    state = _state(blocking_questions=["unresolved question"])
    planned = plan_transition(rb, state, "on_pass", evidence=["demo evidence"], answers="resolved")
    assert planned.blocking_questions == []


def test_idempotent_reapply_is_no_op():
    rb = _rb()
    state = _state(
        current={"stage": "demo_stage", "step": "step_two", "role": "demo_role"},
        result="on_pass",
    )
    planned = plan_transition(rb, state, "on_pass", evidence=["demo evidence"])
    assert planned.no_op is True
