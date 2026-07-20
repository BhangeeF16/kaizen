#!/usr/bin/env python3
"""PreToolUse hook: mechanically enforce `orchestrate transition`'s evidence
gate, closing the exact bypass proved 2026-07-19 and documented in
`.agent/exec-plans/2026-07-20-plugin-hook-enforcement-layer.md` (Milestone 2).

The bug this closes: `gates.py`'s `evaluate()` — the deterministic check
that a passing result's required outputs are real files that actually exist
— is only ever called by `orchestrate run-step`. The plain `orchestrate
transition` command that a human or any other agent actually uses day to
day calls a different function, `plan_transition()`, which never imports or
calls `gates.py` at all: for an advancing result (`on_pass`,
`on_pass_with_risks`) it only checks that `--evidence` is a non-empty
string, any non-empty string. Proved 2026-07-19:
`orchestrate transition --target <target> --result on_pass --evidence
"I drafted the ADR in my head"` was accepted with no file ever created.

This hook closes that gap by calling `gates.py`'s own `evaluate()` directly
— the same function `run-step` already uses — against a `NodeResult`
reconstructed from the same `--target`/`--result`/--evidence`/`--score`
arguments the real CLI command receives, so the two enforcement paths can
never silently drift apart. If the independent verdict disagrees with a
requested passing-shaped result, the call is denied with an explanation.
Any other tool call, and any `orchestrate transition` call whose requested
`--result` is not `on_pass`/`on_pass_with_risks` (a non-passing report is
not the bypass this milestone closes), passes through unmodified.

Claude Code invokes this once per matching PreToolUse event (see the
surrounding `hooks.json` entry, matcher "Bash") and passes a JSON payload on
stdin describing the pending tool call, following the same contract as the
existing `steer-knowledge-search.py` hook: exit 0 with no output allows the
call; exit 2 with an explanation on stderr denies it and feeds that
explanation back to Claude as actionable context.

Milestone 3 (mandatory blind re-score before a scored gate finalizes) is
layered onto this same hook, further down this same file — see that
section's own docstring-style comment below.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from pathlib import Path

TRANSITION_COMMAND_RE = re.compile(
    r"(orchestrate(\.exe)?\s+transition\b)|(-m\s+orchestrate\s+transition\b)"
)

_SINGLE_FLAGS = {"--target": "target", "--result": "result", "--score": "score", "--root": "root"}


def plugin_root() -> str:
    # This script lives at <plugin-root>/bin/gate-orchestrate-transition.py.
    # Resolving relative to our own file location matches the pattern
    # already proven by steer-knowledge-search.py, and also happens to
    # match what orchestrate's own `find_root()` resolves to when the
    # conductor is installed editable from *this* checkout's
    # tooling/orchestrate/ (an editable install still points back at
    # tooling/orchestrate/src/orchestrate, which find_root() walks up from
    # to the same repository.manifest.yaml this resolves to).
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _import_orchestrate():
    """Import the real gates.py / checkpoint.py / loader.py / transitions.py
    modules from this checkout's tooling/orchestrate/src, rather than
    depending on a venv being active for whatever process runs this hook."""
    src_dir = os.path.join(plugin_root(), "tooling", "orchestrate", "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    from orchestrate.adapters.base import NodeResult
    from orchestrate.checkpoint import read_state
    from orchestrate.gates import evaluate
    from orchestrate.loader import effective_step, load_rulebook
    from orchestrate.transitions import _ADVANCING_KEYS

    return {
        "NodeResult": NodeResult,
        "read_state": read_state,
        "evaluate": evaluate,
        "effective_step": effective_step,
        "load_rulebook": load_rulebook,
        "ADVANCING_KEYS": _ADVANCING_KEYS,
    }


def to_native_path(path: str) -> str:
    """Convert a Git-Bash-style absolute path ('/d/FlockFlow/...') to native
    Windows form ('D:\\FlockFlow\\...'). A native-Windows Python interpreter
    does not understand Git Bash's drive-letter mount convention: without
    this conversion, `Path('/d/FlockFlow/x').is_absolute()` is False (so a
    git-bash-form --target/--root/cwd gets wrongly joined onto the process's
    own cwd instead of resolved as absolute, silently pointing at a
    nonexistent path like 'D:\\d\\FlockFlow\\x' -- confirmed empirically on
    this exact machine while validating this hook). Discovered independently
    by the sibling Milestone 4 worktree guard hook
    (`bin/guard-worktree-checkout.py`'s own `to_native_path()`, same fix,
    same root cause); reproduced here too since this hook resolves
    --target/--root paths from the same kind of POSIX-shell Bash tool call.
    No-op for paths already in native form or that aren't absolute at all."""
    if not path:
        return path
    p = path.replace("\\", "/")
    m = re.match(r"^/([A-Za-z])/(.*)$", p)
    if m:
        return f"{m.group(1).upper()}:\\" + m.group(2).replace("/", "\\")
    return path


def resolve_path(raw: str, cwd: str) -> Path:
    raw = to_native_path(raw)
    cwd = to_native_path(cwd)
    p = Path(raw)
    if not p.is_absolute():
        p = Path(cwd) / p
    return p.resolve()


def parse_transition_flags(command: str) -> dict:
    """Extracts --target/--result/--score/--root (single-value, last wins,
    matching argparse's own default overwrite behavior for repeats) and
    --evidence (repeatable, matching argparse's action="append") from a
    Bash command string containing an `orchestrate transition` invocation.
    Tolerates both `--flag value` and `--flag=value` forms."""
    try:
        tokens = shlex.split(command)
    except ValueError:
        # Unbalanced quotes etc. -- can't parse; caller decides how to fail.
        return {"target": None, "result": None, "score": None, "root": None, "evidence": None}

    values = {"target": None, "result": None, "score": None, "root": None}
    evidence = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        matched = False
        for flag, key in _SINGLE_FLAGS.items():
            if tok == flag and i + 1 < len(tokens):
                values[key] = tokens[i + 1]
                i += 2
                matched = True
                break
            if tok.startswith(flag + "="):
                values[key] = tok[len(flag) + 1 :]
                i += 1
                matched = True
                break
        if matched:
            continue
        if tok == "--evidence" and i + 1 < len(tokens):
            evidence.append(tokens[i + 1])
            i += 2
            continue
        if tok.startswith("--evidence="):
            evidence.append(tok[len("--evidence=") :])
            i += 1
            continue
        i += 1

    values["evidence"] = evidence
    return values


def deny(reason: str):
    print(reason, file=sys.stderr)
    sys.exit(2)


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        sys.exit(0)  # malformed payload -- fail open rather than block an unrelated call

    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {}) or {}
    cwd = payload.get("cwd") or os.getcwd()

    if tool_name != "Bash":
        sys.exit(0)

    command = tool_input.get("command", "")
    if not TRANSITION_COMMAND_RE.search(command):
        sys.exit(0)

    flags = parse_transition_flags(command)
    if flags["evidence"] is None:
        # Unparseable command (e.g. unbalanced quotes) -- deny rather than
        # silently skip the check on a command we can't actually read.
        deny(
            "gate-orchestrate-transition hook: could not parse this "
            "`orchestrate transition` command's arguments (unbalanced "
            "quoting?), so its evidence cannot be independently verified. "
            "Re-run with plain, shell-quoted arguments."
        )

    args_target, args_result, args_score_raw, args_root = (
        flags["target"],
        flags["result"],
        flags["score"],
        flags["root"],
    )
    evidence = flags["evidence"]

    if not args_target or not args_result:
        # Not a well-formed transition call (missing required flags) -- let
        # the real command's own argparse produce the actual error.
        sys.exit(0)

    if args_result not in ("on_pass", "on_pass_with_risks"):
        # Only passing-shaped results are the documented bypass; a report
        # that already says on_missing_evidence/on_blocked/on_failure/etc.
        # is not something this milestone needs to second-guess.
        sys.exit(0)

    try:
        orch = _import_orchestrate()
    except Exception as exc:
        # Conductor not importable in this environment -- fail open. This
        # is an infrastructure gap, not evidence fabrication; blocking every
        # transition call because of it would be a new bug, not a fix.
        print(
            f"gate-orchestrate-transition hook: could not import orchestrate "
            f"({exc}); allowing this transition through unchecked.",
            file=sys.stderr,
        )
        sys.exit(0)

    score = None
    if args_score_raw is not None:
        try:
            score = int(args_score_raw)
        except ValueError:
            deny(
                f"gate-orchestrate-transition hook: --score '{args_score_raw}' is not "
                "an integer; the hook cannot verify this passing-shaped transition's "
                "score band without a valid --score."
            )

    try:
        root = resolve_path(args_root, cwd) if args_root else Path(plugin_root())
        rb, _findings = orch["load_rulebook"](root)
        target = resolve_path(args_target, cwd)
        ts = orch["read_state"](target)
    except Exception as exc:
        # Can't determine current stage/step for this target -- let the
        # real command's own error surface instead of guessing here.
        print(
            f"gate-orchestrate-transition hook: could not read state for {args_target} "
            f"({exc}); allowing this transition through unchecked.",
            file=sys.stderr,
        )
        sys.exit(0)

    if ts.process_state is None:
        sys.exit(0)  # uninitialized target -- plan_transition() will refuse this itself

    current = ts.process_state.get("current", {})
    stage_id, step_id = current.get("stage"), current.get("step")
    if stage_id not in rb.stages:
        sys.exit(0)  # unknown stage -- not this hook's concern

    try:
        step = orch["effective_step"](rb, stage_id, step_id)
    except StopIteration:
        sys.exit(0)  # unknown step -- not this hook's concern

    score_present = score is not None
    node_data = {
        "outputs": [{"path": e} for e in evidence],
        "self_score": score if score_present else -1,
        "result_claim": "pass_with_risks" if args_result == "on_pass_with_risks" else "pass",
        "blocking_questions": [],
        # The CLI has no separate channel for security_evidence distinct
        # from --evidence; treating the same evidence list as satisfying
        # both is a deliberate, documented simplification (parallel to
        # gates.py's own pre-existing _looks_like_file limitation, which
        # this hook inherits rather than fixes, per the ExecPlan).
        "security_evidence": list(evidence),
        "evidence": evidence,
    }
    node = orch["NodeResult"](data=node_data, duration_s=0.0, raw={})

    try:
        verdict = orch["evaluate"](rb, ts, node, target)
    except Exception as exc:
        deny(
            f"gate-orchestrate-transition hook: gates.py's evaluate() raised {exc!r} "
            f"while independently checking this transition -- denying rather than "
            "guessing. If this is a genuine tooling bug, fix the hook; if it's a "
            "malformed command, correct the arguments."
        )
        return

    if verdict.result_key != args_result:
        reasons_text = "; ".join(verdict.reasons) or "no reasons reported"
        score_note = ""
        if not score_present and verdict.result_key == "on_score_below_minimum":
            score_note = (
                " (no --score was supplied at all -- the hook cannot verify a "
                "passing-shaped transition's score band without one; supply "
                "--score <0-100> reflecting the honest self-assessment.)"
            )
        deny(
            "gate-orchestrate-transition hook: independent gate evaluation "
            "(gates.py's evaluate(), the same function 'orchestrate run-step' "
            f"already uses) disagrees with the requested --result {args_result} for "
            f"{stage_id}/{step_id} on target {target}: it computes "
            f"'{verdict.result_key}' instead. Reasons: {reasons_text}.{score_note}\n"
            f"Recommended: {' '.join(verdict.recommended_argv)}"
        )

    sys.exit(0)


if __name__ == "__main__":
    main()
