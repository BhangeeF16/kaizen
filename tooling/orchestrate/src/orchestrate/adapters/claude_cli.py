"""HarnessAdapter implementation that runs a step through `claude -p` headless."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from jsonschema import Draft202012Validator

from .base import Envelope, NodeResult

SCHEMA_PATH = Path(__file__).parent.parent / "schemas" / "node-result.schema.json"


class ClaudeCliAdapter:
    name = "claude-cli"

    def run(self, envelope: Envelope, max_turns: int = 40, timeout_s: int = 900) -> NodeResult:
        cmd = [
            "claude",
            "-p",
            "--append-system-prompt",
            envelope.system_prompt,
            "--output-format",
            "json",
            "--max-turns",
            str(max_turns),
            "--allowedTools",
            *envelope.allowed_tools,
            "--permission-mode",
            "acceptEdits",
        ]
        for d in envelope.add_dirs:
            cmd += ["--add-dir", str(d)]

        start = time.monotonic()
        proc = subprocess.run(
            cmd,
            input=envelope.user_prompt,
            cwd=str(envelope.cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout_s,
        )
        duration_s = time.monotonic() - start

        try:
            raw = json.loads(proc.stdout)
        except json.JSONDecodeError:
            raw = {"stdout": proc.stdout, "stderr": proc.stderr, "returncode": proc.returncode}

        if not envelope.result_path.is_file():
            raise RuntimeError(
                f"claude-cli adapter: expected answer sheet at {envelope.result_path}, not found "
                f"(exit={proc.returncode}); stderr: {proc.stderr[:2000]}"
            )

        with open(envelope.result_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        errors = list(Draft202012Validator(schema).iter_errors(data))
        if errors:
            messages = "; ".join(e.message for e in errors)
            raise RuntimeError(f"claude-cli adapter: result.json fails node-result schema: {messages}")

        return NodeResult(data=data, duration_s=duration_s, raw=raw)
