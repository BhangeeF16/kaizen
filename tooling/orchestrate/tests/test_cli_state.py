from pathlib import Path

from orchestrate.cli import main

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "mini-rulebook"


def test_init_bootstraps_from_readme_status_block(tmp_path: Path, capsys):
    target = tmp_path / "demo-target"
    target.mkdir()
    (target / "README.md").write_text(
        "# Demo Target\n\n"
        "## Status\n\n"
        "- **Stage:** demo_stage\n"
        "- **Step:** step_two\n"
        "- **Role:** demo_role\n"
        "- **Result:** pass\n"
        "- **Blocking Questions:** []\n"
        "- **Last Updated:** 2026-07-10\n",
        encoding="utf-8",
    )

    rc = main(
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
            "DEMO-0002",
        ]
    )
    assert rc == 0
    assert (target / "process-state.yaml").is_file()

    rc = main(["state", "check", "--target", str(target)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "clean" in out


def test_init_refuses_when_already_initialized(tmp_path: Path):
    target = tmp_path / "demo-target"
    target.mkdir()
    (target / "README.md").write_text("# Demo Target\n", encoding="utf-8")
    args = [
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
        "DEMO-0003",
    ]
    assert main(args) == 0
    assert main(args) == 1


def test_state_check_uninitialized_target(tmp_path: Path):
    target = tmp_path / "bare-target"
    target.mkdir()
    rc = main(["state", "check", "--target", str(target)])
    assert rc == 3
