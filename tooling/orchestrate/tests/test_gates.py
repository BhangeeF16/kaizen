from pathlib import Path

from orchestrate.adapters.base import NodeResult
from orchestrate.checkpoint import TargetState
from orchestrate.gates import evaluate
from orchestrate.loader import load_rulebook

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "mini-rulebook"


def _rb():
    rb, findings = load_rulebook(FIXTURE_ROOT)
    assert not [f for f in findings if f.severity == "error"]
    return rb


def _state(step: str, target_dir: Path) -> TargetState:
    process_state = {
        "target": {"type": "demo_target", "id": "DEMO-0001"},
        "process": {"id": "demo", "manifest": "$root/manifests/process.manifest.yaml"},
        "status": "in_progress",
        "current": {"stage": "demo_stage", "step": step, "role": "demo_role"},
        "last_transition": {"result": "not_started", "evidence": []},
        "blocking_questions": [],
        "assumptions": [],
        "risks": [],
        "updated_at": "2026-07-16",
    }
    return TargetState(target_dir=target_dir, readme=None, process_state=process_state, drift=[])


def _node(data: dict) -> NodeResult:
    base = {
        "step": "step_one",
        "role": "demo_role",
        "self_score": 95,
        "result_claim": "pass",
        "outputs": [],
        "evidence": ["evidence line"],
        "open_questions": [],
        "blocking_questions": [],
    }
    base.update(data)
    return NodeResult(data=base, duration_s=1.0, raw={})


def test_blocked_when_blocking_questions_present(tmp_path):
    rb = _rb()
    state = _state("step_one", tmp_path)
    node = _node({"blocking_questions": ["unresolved"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_blocked"


def test_missing_evidence_when_required_file_absent(tmp_path):
    rb = _rb()
    state = _state("step_one", tmp_path)
    node = _node({"outputs": []})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_missing_evidence"


def test_pass_when_required_file_present(tmp_path):
    rb = _rb()
    (tmp_path / "demo.md").write_text("content", encoding="utf-8")
    state = _state("step_one", tmp_path)
    node = _node({"outputs": [{"path": "demo.md"}], "self_score": 95})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_pass"


def test_security_gap_when_no_security_evidence(tmp_path):
    rb = _rb()
    state = _state("step_two", tmp_path)
    node = _node({"security_evidence": []})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_security_gap"


def test_score_below_minimum(tmp_path):
    rb = _rb()
    state = _state("step_two", tmp_path)
    node = _node({"self_score": 50, "security_evidence": ["ok"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_score_below_minimum"


def test_pass_with_risks_band_regardless_of_claim(tmp_path):
    rb = _rb()
    state = _state("step_two", tmp_path)
    node = _node({"self_score": 85, "result_claim": "pass", "security_evidence": ["ok"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_pass_with_risks"


def test_pass_at_or_above_preferred_with_pass_claim(tmp_path):
    rb = _rb()
    state = _state("step_two", tmp_path)
    node = _node({"self_score": 95, "result_claim": "pass", "security_evidence": ["ok"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_pass"


def test_pass_with_risks_at_or_above_preferred_when_node_flags_risk(tmp_path):
    rb = _rb()
    state = _state("step_two", tmp_path)
    node = _node({"self_score": 95, "result_claim": "pass_with_risks", "security_evidence": ["ok"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_pass_with_risks"


def test_recommended_argv_includes_question_when_blocked(tmp_path):
    rb = _rb()
    state = _state("step_one", tmp_path)
    node = _node({"blocking_questions": ["Who owns X?", "What scope?"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert verdict.result_key == "on_blocked"
    assert "--question" in verdict.recommended_argv
    q_index = verdict.recommended_argv.index("--question")
    assert "Who owns X?" in verdict.recommended_argv[q_index + 1]


def test_recommended_argv_includes_evidence_and_score(tmp_path):
    rb = _rb()
    state = _state("step_two", tmp_path)
    node = _node({"self_score": 95, "evidence": ["e1", "e2"], "security_evidence": ["ok"]})
    verdict = evaluate(rb, state, node, tmp_path)
    assert "--evidence" in verdict.recommended_argv
    assert "e1" in verdict.recommended_argv
    assert "e2" in verdict.recommended_argv
    assert "95" in verdict.recommended_argv
