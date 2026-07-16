"""Append-only JSONL transition/run journal."""

from __future__ import annotations

import json
from pathlib import Path


def default_journal_path(start: Path | None = None) -> Path:
    current = (start or Path(__file__).parent).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / ".agent").is_dir():
            return candidate / ".agent" / "runs" / "journal.jsonl"
    return Path.home() / ".orchestrate" / "runs" / "journal.jsonl"


def append(journal_path: Path, record: dict) -> None:
    journal_path = Path(journal_path)
    journal_path.parent.mkdir(parents=True, exist_ok=True)
    with open(journal_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
