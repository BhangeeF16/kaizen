import pytest


@pytest.fixture(autouse=True)
def _isolated_journal(tmp_path, monkeypatch):
    """Every test's CLI-driven journal writes go to a per-test tmp path, never the real machine journal."""
    import orchestrate.cli as cli_module

    monkeypatch.setattr(cli_module, "default_journal_path", lambda: tmp_path / ".agent" / "runs" / "journal.jsonl")
