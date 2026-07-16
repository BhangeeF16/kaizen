from pathlib import Path

from orchestrate.checkpoint import parse_status_block, read_state, render_status_block, write_state, StatusBlock

REAL_BLOCK = """# UI Capability

Some intro text.

## Status

- **Stage:** design
- **Step:** finalize_promoted_knowledge
- **Role:** solution_architect
- **Result:** pass
- **Blocking Questions:** []
- **Last Updated:** 2026-07-14

`pass`: this `knowledge_update` run is finalized. Explanation paragraph here.

## Next Section

Other content.
"""


def test_round_trip_on_captured_real_block():
    parsed = parse_status_block(REAL_BLOCK)
    assert parsed is not None
    rendered = render_status_block(parsed)
    rendered_bullets = [
        line for line in rendered.splitlines() if line.startswith("- **")
    ]
    original_bullets = [
        line.strip()
        for line in REAL_BLOCK.splitlines()
        if line.strip().startswith("- **")
    ]
    assert rendered_bullets == original_bullets


def test_parse_missing_block_returns_none():
    assert parse_status_block("# No status here\n") is None


def test_write_state_preserves_surrounding_readme_content(tmp_path: Path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "README.md").write_text(REAL_BLOCK, encoding="utf-8")

    process_state = {
        "target": {"type": "documentation_area", "id": "DEMO"},
        "process": {"id": "demo", "manifest": "$root/manifests/process.manifest.yaml"},
        "status": "in_progress",
        "current": {"stage": "design", "step": "finalize_promoted_knowledge", "role": "solution_architect"},
        "last_transition": {"result": "pass", "evidence": ["evidence.md"]},
        "blocking_questions": [],
        "assumptions": [],
        "risks": [],
        "updated_at": "2026-07-16",
    }
    status = StatusBlock(
        stage="design",
        step="finalize_promoted_knowledge",
        role="solution_architect",
        result="pass",
        blocking_questions=[],
        last_updated="2026-07-16",
        prose="updated prose",
    )
    write_state(target, process_state, status)

    new_readme = (target / "README.md").read_text(encoding="utf-8")
    assert "# UI Capability" in new_readme
    assert "## Next Section" in new_readme
    assert "Other content." in new_readme
    assert "updated prose" in new_readme

    ts = read_state(target)
    assert ts.process_state["current"]["step"] == "finalize_promoted_knowledge"
    assert ts.drift == []


def test_drift_detection(tmp_path: Path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "README.md").write_text(REAL_BLOCK, encoding="utf-8")
    (target / "process-state.yaml").write_text(
        "target:\n  type: documentation_area\n  id: DEMO\n"
        "process:\n  id: demo\n  manifest: $root/manifests/process.manifest.yaml\n"
        "status: in_progress\n"
        "current:\n  stage: implementation\n  step: kickoff_readiness\n  role: team_lead\n"
        "last_transition:\n  result: pass\n  evidence: []\n"
        "blocking_questions: []\nassumptions: []\nrisks: []\nupdated_at: '2026-07-14'\n",
        encoding="utf-8",
    )
    ts = read_state(target)
    assert ts.drift, "expected drift between README (design) and process-state.yaml (implementation)"
    assert any("stage" in d for d in ts.drift)
