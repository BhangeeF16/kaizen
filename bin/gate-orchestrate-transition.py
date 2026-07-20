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
explanation back to Claude as actionable context. `main()` splits the raw
Bash command on shell control operators (`split_shell_segments()`) and
checks each `orchestrate transition`-matching segment independently
(`check_segment()`) -- a compound command chaining a genuine transition with
a fabricated one otherwise let the fabricated one ride through on the
genuine one's evidence, found by this hook's own Milestone 3 blind re-score
(2026-07-20) and fixed the same day; see `split_shell_segments()`'s
docstring for the exact mechanism.

Milestone 3 (mandatory blind re-score before a scored gate finalizes) is
layered onto this same per-segment check: once Milestone 2's own check
above agrees a passing-shaped transition is genuinely earned, a further
check (see `_blind_rescore.py` and the block near the end of
`check_segment()` below) requires an on-disk blind-re-score record — an
independent second opinion on the score, per
`competencies/delivery-governance.md`'s "Blind Re-Score" section — to exist
for this exact target/stage/step before letting the transition through.
Every gate in this rulebook routes on a numeric score (`gates.py`'s own
`gate.get("minimum_score", 80)` defaults one in even when a stage's
`gate_defaults` doesn't set it explicitly), so this check applies to every
passing-shaped transition Milestone 2 already agrees with, not only
`code_review`/`verification` specifically — matching
`delivery-governance.md`'s own "every gate that routes on a numeric score"
framing.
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

_SHELL_OPERATORS = ("&&", "||", ";", "|")


def split_shell_segments(command: str) -> list:
    """Splits a Bash command string into separate simple-command segments on
    &&, ||, ;, |, and newlines -- quote-aware (an operator inside a single-
    or double-quoted string is not treated as a delimiter).

    Why this exists: a compound command chaining two `orchestrate transition`
    invocations (`orchestrate transition ... --evidence real.md --score 92 &&
    orchestrate transition ... --evidence "fabricated"`) defeated an earlier
    version of this hook that tokenized the *entire* command as one flat
    stream and took the last --target/--result/--score plus the *union* of
    every --evidence across both invocations -- so a genuine first call's
    real evidence silently covered a fabricated second call's claim,
    reopening the exact bypass this hook exists to close. Found by a code
    reviewer's blind re-score of this hook's own first version (Milestone 3
    validation, 2026-07-20) and empirically confirmed against the real CLI
    before this fix. Each segment below is now checked independently, using
    only its own flags -- see `main()`.

    Best-effort, not a full shell grammar: doesn't specially handle unspaced
    operators ('a&&b' with no surrounding whitespace), here-docs, or
    subshells/command substitution. Matches this codebase's existing
    precedent of simple, good-enough Bash-parsing heuristics over a real
    shell grammar (steer-knowledge-search.py's own regex-based approach).

    Backslash-escape aware (a second, separate blind-re-score of this same
    hook found and fixed this, 2026-07-20, after the first fix above landed
    but before either was committed): a bare backslash-escaped quote
    (`\\"`) outside single quotes is a *literal* character in real POSIX
    shells, not a quote-open -- an earlier version of this function didn't
    know that, so a single stray `\\"` anywhere in the command (as
    plausible from an agent quoting text that itself contains a quote as
    from an adversarial attempt) left `in_double` stuck `True` for the rest
    of the string, suppressing all further operator detection and silently
    re-merging what should have been two independent segments -- reopening
    the exact union/last-wins bypass this function exists to close.
    Verified against real bash's own parsing of the same string before
    fixing. Per POSIX, single quotes allow no escaping at all (a backslash
    inside them is just a literal character), so escape-consumption below
    is deliberately skipped while `in_single` is true."""
    segments = []
    current = []
    in_single = False
    in_double = False
    i, n = 0, len(command)
    while i < n:
        ch = command[i]
        if ch == "\\" and not in_single and i + 1 < n:
            # Outside single quotes, a backslash escapes the very next
            # character (POSIX): consume both as literal content without
            # letting that character toggle quote state or split on an
            # operator.
            current.append(ch)
            current.append(command[i + 1])
            i += 2
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            current.append(ch)
            i += 1
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
            current.append(ch)
            i += 1
            continue
        if not in_single and not in_double:
            op = next((o for o in _SHELL_OPERATORS if command.startswith(o, i)), None)
            if op is None and ch == "\n":
                op = "\n"
            if op is not None:
                segments.append("".join(current))
                current = []
                i += len(op)
                continue
        current.append(ch)
        i += 1
    segments.append("".join(current))
    return segments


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


def check_segment(command: str, cwd: str) -> None:
    """Checks ONE simple-command segment (already split from any compound
    Bash command by `split_shell_segments` -- see its docstring for why
    per-segment isolation matters). Calls `deny()` (which exits the process)
    if this segment's own `orchestrate transition` invocation should be
    denied; returns normally (no side effect) if it should be allowed or
    isn't an `orchestrate transition` invocation at all."""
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
        return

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
        return

    if args_result not in orch["ADVANCING_KEYS"]:
        # Only passing-shaped results are the documented bypass; a report
        # that already says on_missing_evidence/on_blocked/on_failure/etc.
        # is not something this milestone needs to second-guess. Checked
        # against the real transitions._ADVANCING_KEYS constant (imported
        # above), not a hardcoded duplicate, so this can't silently drift
        # from the real CLI's own definition of "advancing."
        return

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
        return

    if ts.process_state is None:
        return  # uninitialized target -- plan_transition() will refuse this itself

    current = ts.process_state.get("current", {})
    stage_id, step_id = current.get("stage"), current.get("step")
    if stage_id not in rb.stages:
        return  # unknown stage -- not this hook's concern

    try:
        step = orch["effective_step"](rb, stage_id, step_id)
    except StopIteration:
        return  # unknown step -- not this hook's concern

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
        recommended_argv = list(verdict.recommended_argv)
        if not score_present:
            # self_score was a -1 sentinel (no real --score was given) --
            # don't let that leak into the suggested next command as if -1
            # were a real, meaningful score.
            score_note = (
                " (no --score was supplied at all -- the hook cannot verify a "
                "passing-shaped transition's score band without one; supply "
                "--score <0-100> reflecting the honest self-assessment.)"
            )
            for i, tok in enumerate(recommended_argv):
                if tok == "--score" and i + 1 < len(recommended_argv):
                    recommended_argv[i + 1] = "<0-100>"
        deny(
            "gate-orchestrate-transition hook: independent gate evaluation "
            "(gates.py's evaluate(), the same function 'orchestrate run-step' "
            f"already uses) disagrees with the requested --result {args_result} for "
            f"{stage_id}/{step_id} on target {target}: it computes "
            f"'{verdict.result_key}' instead. Reasons: {reasons_text}.{score_note}\n"
            f"Recommended: {' '.join(recommended_argv)}"
        )

    # --- Milestone 3: mandatory blind re-score before a scored gate finalizes ---
    # Reached only once Milestone 2's own independent evaluate() already
    # agrees this is a genuine on_pass/on_pass_with_risks. Every step's gate
    # in this rulebook routes on a numeric score (gates.py defaults
    # minimum_score/preferred_score to 80/90 even when a stage's
    # gate_defaults omits them), so this applies unconditionally here, not
    # only to code_review/verification -- matching delivery-governance.md's
    # own "every gate that routes on a numeric score" framing.
    try:
        import _blind_rescore
    except Exception as exc:
        print(
            f"gate-orchestrate-transition hook: could not import _blind_rescore "
            f"({exc}); allowing this transition through without the blind-re-score "
            "check.",
            file=sys.stderr,
        )
        return

    record, record_path, problems = _blind_rescore.load_record(target, stage_id, step_id)
    if record is None:
        deny(
            "gate-orchestrate-transition hook (Milestone 3 -- mandatory blind "
            f"re-score): {'; '.join(problems)}. This step's gate routes on a "
            "numeric score, so competencies/delivery-governance.md's Blind "
            "Re-Score practice is mandatory before a passing-shaped transition is "
            "recorded: dispatch a code-reviewer-role agent for findings only, then "
            "a team-lead-role agent (given only those findings, never the diff or "
            "the original self-report) for the score, transition decision, and "
            "residual risk statement, then record it with:\n"
            f'  python3 bin/record-blind-rescore.py --target "{target}" --stage {stage_id} '
            f'--step {step_id} --score <n> --decision {args_result} '
            '--residual-risk "<statement>" --evidence "<what was reviewed>"'
        )

    if record["transition_decision"] != args_result:
        deny(
            "gate-orchestrate-transition hook (Milestone 3 -- mandatory blind "
            f"re-score): the recorded blind re-score at {record_path} decided "
            f"'{record['transition_decision']}', not '{args_result}'. Per "
            "delivery-governance.md's Blind Re-Score section: when the blind "
            "score's transition decision differs from what's about to be "
            "recorded, do not silently keep the more favorable one. Re-run with "
            f"--result {record['transition_decision']}, or re-run the blind "
            "re-score if circumstances genuinely changed and record a new one."
        )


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

    # Split on shell control operators so a compound command chaining a
    # genuine transition with a fabricated one can't smuggle the fabricated
    # one through on the genuine one's evidence -- see
    # split_shell_segments()'s own docstring for the exact bug this closes.
    for segment in split_shell_segments(command):
        if TRANSITION_COMMAND_RE.search(segment):
            check_segment(segment, cwd)  # calls deny() (exits 2) on failure; else returns

    sys.exit(0)


if __name__ == "__main__":
    main()
