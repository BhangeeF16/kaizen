import json
from pathlib import Path

import orchestrate.cli as cli_module
from orchestrate.adapters.base import NodeResult
from orchestrate.cli import main

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "mini-rulebook"


class FakeAdapter:
    name = "fake"

    def run(self, envelope, max_turns, timeout_s):
        data = {
            "step": "step_one",
            "role": "demo_role",
            "self_score": 95,
            "result_claim": "pass",
            "outputs": [{"path": "demo.md", "description": "demo output"}],
            "evidence": ["demo.md written"],
            "open_questions": [],
            "blocking_questions": [],
        }
        envelope.result_path.parent.mkdir(parents=True, exist_ok=True)
        envelope.result_path.write_text(json.dumps(data), encoding="utf-8")
        (envelope.cwd / "demo.md").write_text("demo content", encoding="utf-8")
        return NodeResult(data=data, duration_s=0.01, raw={"fake": True})


def test_run_step_dry_run_prints_envelope(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli_module, "_ADAPTERS", {"fake": FakeAdapter})
    target = tmp_path / "target"
    target.mkdir()
    assert (
        main(
            [
                "init",
                "--root",
                str(FIXTURE_ROOT),
                "--target",
                str(target),
                "--process",
                "demo",
                "--type",
                "demo_target",
                "--id",
                "DEMO-RS-1",
            ]
        )
        == 0
    )
    rc = main(["run-step", "--root", str(FIXTURE_ROOT), "--target", str(target), "--adapter", "fake", "--dry-run"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Demo Role" in out
    assert "result.json" in out


def test_run_step_commit_applies_transition(tmp_path, monkeypatch):
    monkeypatch.setattr(cli_module, "_ADAPTERS", {"fake": FakeAdapter})
    target = tmp_path / "target"
    target.mkdir()
    assert (
        main(
            [
                "init",
                "--root",
                str(FIXTURE_ROOT),
                "--target",
                str(target),
                "--process",
                "demo",
                "--type",
                "demo_target",
                "--id",
                "DEMO-RS-2",
            ]
        )
        == 0
    )
    rc = main(["run-step", "--root", str(FIXTURE_ROOT), "--target", str(target), "--adapter", "fake", "--commit"])
    assert rc == 0

    rc = main(["state", "show", "--target", str(target), "--json"])
    assert rc == 0

    journal_path = tmp_path / ".agent" / "runs" / "journal.jsonl"
    assert journal_path.is_file()
    lines = journal_path.read_text(encoding="utf-8").splitlines()
    events = [json.loads(line)["event"] for line in lines]
    assert "run_step" in events
    assert "transition" in events
