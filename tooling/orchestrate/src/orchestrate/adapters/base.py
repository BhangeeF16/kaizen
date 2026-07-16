"""HarnessAdapter protocol and shared Envelope/NodeResult types."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass
class Envelope:
    system_prompt: str
    user_prompt: str
    cwd: Path
    allowed_tools: list
    add_dirs: list
    result_path: Path


@dataclass
class NodeResult:
    data: dict
    duration_s: float
    raw: dict


class HarnessAdapter(Protocol):
    name: str

    def run(self, envelope: Envelope, max_turns: int, timeout_s: int) -> NodeResult: ...
