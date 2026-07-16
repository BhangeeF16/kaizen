"""Optional HarnessAdapter implementation using the claude-agent-sdk query API (the `[sdk]` extra)."""

from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

from jsonschema import Draft202012Validator

from .base import Envelope, NodeResult

SCHEMA_PATH = Path(__file__).parent.parent / "schemas" / "node-result.schema.json"


class ClaudeSdkAdapter:
    name = "claude-sdk"

    def run(self, envelope: Envelope, max_turns: int = 40, timeout_s: int = 900) -> NodeResult:
        return asyncio.run(self._run_async(envelope, max_turns, timeout_s))

    async def _run_async(self, envelope: Envelope, max_turns: int, timeout_s: int) -> NodeResult:
        from claude_agent_sdk import ClaudeAgentOptions, query

        options = ClaudeAgentOptions(
            allowed_tools=list(envelope.allowed_tools),
            system_prompt=envelope.system_prompt,
            permission_mode="acceptEdits",
            max_turns=max_turns,
            cwd=str(envelope.cwd),
            add_dirs=[str(d) for d in envelope.add_dirs],
        )

        start = time.monotonic()
        raw_messages = []

        async def _collect():
            async for message in query(prompt=envelope.user_prompt, options=options):
                raw_messages.append(repr(message))

        await asyncio.wait_for(_collect(), timeout=timeout_s)
        duration_s = time.monotonic() - start

        if not envelope.result_path.is_file():
            raise RuntimeError(f"claude-sdk adapter: expected answer sheet at {envelope.result_path}, not found")

        with open(envelope.result_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        errors = list(Draft202012Validator(schema).iter_errors(data))
        if errors:
            messages = "; ".join(e.message for e in errors)
            raise RuntimeError(f"claude-sdk adapter: result.json fails node-result schema: {messages}")

        return NodeResult(data=data, duration_s=duration_s, raw={"messages": raw_messages})
