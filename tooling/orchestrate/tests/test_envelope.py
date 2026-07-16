import shutil
from pathlib import Path

from orchestrate.checkpoint import TargetState
from orchestrate.crossref import crossref
from orchestrate.envelope import build_envelope
from orchestrate.loader import load_rulebook

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "mini-rulebook"


def _state(target_dir: Path) -> TargetState:
    process_state = {
        "target": {"type": "demo_target", "id": "DEMO-0001"},
        "process": {"id": "demo", "manifest": "$root/manifests/process.manifest.yaml"},
        "status": "in_progress",
        "current": {"stage": "demo_stage", "step": "step_one", "role": "demo_role"},
        "last_transition": {"result": "not_started", "evidence": []},
        "blocking_questions": [],
        "assumptions": [],
        "risks": [],
        "updated_at": "2026-07-16",
    }
    return TargetState(target_dir=target_dir, readme=None, process_state=process_state, drift=[])


def test_envelope_contains_role_competency_schema_and_guardrails(tmp_path):
    rb, findings = load_rulebook(FIXTURE_ROOT)
    assert not [f for f in findings if f.severity == "error"]

    target_dir = tmp_path / "target"
    target_dir.mkdir()
    run_dir = tmp_path / "run"
    run_dir.mkdir()

    env = build_envelope(rb, _state(target_dir), target_dir, run_dir)

    assert "Demo Role" in env.system_prompt
    assert "--- source: competencies/demo.md ---" in env.system_prompt
    assert "Fixture content" in env.system_prompt

    assert "## Judgment appendix (stage playbook)" in env.user_prompt
    assert "Two-line judgment stub" in env.user_prompt
    assert '"result_claim"' in env.user_prompt
    assert str(env.result_path) in env.user_prompt
    assert 'Do not edit the "## Status" section' in env.user_prompt
    assert "Do not expand scope beyond this step's required outputs" in env.user_prompt
    assert env.allowed_tools == ["Read", "Grep", "Glob", "Write", "Edit"]
    assert env.cwd == target_dir
    assert env.result_path == run_dir / "result.json"


def test_envelope_skips_appendix_when_playbook_missing(tmp_path, capsys):
    fixture_copy = tmp_path / "mini-rulebook"
    shutil.copytree(FIXTURE_ROOT, fixture_copy)
    (fixture_copy / "playbooks" / "demo.md").unlink()

    rb, schema_findings = load_rulebook(fixture_copy)
    findings = schema_findings + crossref(rb)
    # missing playbook file is a lint error (check 4), but envelope assembly must still degrade gracefully
    assert any("playbook" in f.locus for f in findings if f.severity == "error")

    target_dir = tmp_path / "target"
    target_dir.mkdir()
    run_dir = tmp_path / "run"
    run_dir.mkdir()

    env = build_envelope(rb, _state(target_dir), target_dir, run_dir)
    assert "## Judgment appendix" not in env.user_prompt

    stderr = capsys.readouterr().err
    assert "notice" in stderr
    assert "judgment appendix omitted" in stderr
