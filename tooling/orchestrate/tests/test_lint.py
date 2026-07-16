import shutil
from pathlib import Path

import pytest
import yaml

from orchestrate.crossref import crossref
from orchestrate.loader import load_rulebook

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "mini-rulebook"


def _load_yaml(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _dump_yaml(path: Path, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, sort_keys=False)


def _copy_fixture(tmp_path: Path) -> Path:
    dest = tmp_path / "mini-rulebook"
    shutil.copytree(FIXTURE_ROOT, dest)
    return dest


def _lint(root: Path):
    rb, schema_findings = load_rulebook(root)
    return schema_findings + crossref(rb)


def test_valid_fixture_lints_clean():
    findings = _lint(FIXTURE_ROOT)
    errors = [f for f in findings if f.severity == "error"]
    assert errors == [], errors


def test_missing_step(tmp_path):
    root = _copy_fixture(tmp_path)
    stage_path = root / "stages" / "demo_stage.stage.yaml"
    data = _load_yaml(stage_path)
    data["transition_defaults"]["on_pass"] = {"stage": "demo_stage", "step": "nonexistent_step"}
    _dump_yaml(stage_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("nonexistent_step" in f.message for f in errors)


def test_unknown_role(tmp_path):
    root = _copy_fixture(tmp_path)
    stage_path = root / "stages" / "demo_stage.stage.yaml"
    data = _load_yaml(stage_path)
    data["steps"][0]["role"] = "nonexistent_role"
    _dump_yaml(stage_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("nonexistent_role" in f.message for f in errors)


def test_dangling_path(tmp_path):
    root = _copy_fixture(tmp_path)
    manifest_path = root / "manifests" / "stage.manifest.yaml"
    data = _load_yaml(manifest_path)
    data["stages"][0]["playbook"] = "$root/playbooks/does-not-exist.md"
    _dump_yaml(manifest_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("does-not-exist.md" in f.message for f in errors)


def test_missing_transition_key(tmp_path):
    root = _copy_fixture(tmp_path)
    stage_path = root / "stages" / "demo_stage.stage.yaml"
    data = _load_yaml(stage_path)
    del data["transition_defaults"]["on_docs_drift"]
    _dump_yaml(stage_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("missing required key 'on_docs_drift'" in f.message for f in errors)


def test_extra_transition_key(tmp_path):
    root = _copy_fixture(tmp_path)
    stage_path = root / "stages" / "demo_stage.stage.yaml"
    data = _load_yaml(stage_path)
    data["transition_defaults"]["on_bogus_key"] = {"action": "stop_for_manual_approval"}
    _dump_yaml(stage_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("on_bogus_key" in f.message and "not in the declared vocabulary" in f.message for f in errors)


def test_bad_gate_scores(tmp_path):
    root = _copy_fixture(tmp_path)
    stage_path = root / "stages" / "demo_stage.stage.yaml"
    data = _load_yaml(stage_path)
    data["gate_defaults"]["minimum_score"] = 95
    data["gate_defaults"]["preferred_score"] = 90
    _dump_yaml(stage_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("minimum_score" in f.message and "preferred_score" in f.message for f in errors)


def test_unregistered_competency(tmp_path):
    root = _copy_fixture(tmp_path)
    role_path = root / "manifests" / "execution-role.manifest.yaml"
    data = _load_yaml(role_path)
    data["roles"]["demo_role"]["competencies"].append("nonexistent_competency")
    _dump_yaml(role_path, data)
    errors = [f for f in _lint(root) if f.severity == "error"]
    assert any("nonexistent-competency.md" in f.message for f in errors)


@pytest.mark.realrepo
def test_real_repository_lints_clean():
    from orchestrate.loader import find_root

    root = find_root(Path(__file__).parent.parent)
    findings = _lint(root)
    errors = [f for f in findings if f.severity == "error"]
    assert errors == [], errors
    assert len(findings) >= 0
