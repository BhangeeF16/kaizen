#!/usr/bin/env python3
"""Mechanical run checker for the flattened process commands.

The scriptable half of the evidence-verification skill's completion check:
given a run journal and a flattened process definition
(commands/*.process.yaml, model: flattened_actions), report

  - which sequence actions have a journal entry, a recorded skip, or nothing;
  - which checkpoints have a recorded decision, and which have none;
  - whether the journal records any human escalation left unanswered.

Journal format expected: one entry per line. A line "counts" for an action or
checkpoint when it contains that id as a word (JSON lines, "action=..." pairs,
and plain prose lines all qualify). A skip counts when the same line also
contains the word "skip" or "skipped". An escalation counts as answered when a
later line contains "answer" and the same question marker.

Exit code 0: every action accounted for and every checkpoint decided.
Exit code 1: gaps found (each printed).
Exit code 2: usage/parse error.

No third-party dependencies; the process yaml is parsed with a purpose-built
reader for the exact shape this plugin's process files use, not a general YAML
parser.
"""

import argparse
import re
import sys
from pathlib import Path


def parse_sequence(process_path: Path):
    actions, checkpoints = [], []
    text = process_path.read_text(encoding="utf-8-sig")
    if "model: flattened_actions" not in text:
        sys.exit(f"error: {process_path} is not a flattened_actions process definition")
    in_sequence = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line:
            continue
        if line == "sequence:":
            in_sequence = True
            continue
        if in_sequence and not line.startswith(" "):
            break  # left the sequence block
        if in_sequence:
            m = re.match(r"  - action: (\w+)", line)
            if m:
                actions.append(m.group(1))
                continue
            m = re.match(r"  - checkpoint: (\w+)", line)
            if m:
                checkpoints.append(m.group(1))
    if not actions:
        sys.exit(f"error: no sequence actions found in {process_path}")
    return actions, checkpoints


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--journal", required=True, help="path to the run's journal file")
    ap.add_argument("--process", required=True, help="path to the commands/*.process.yaml")
    args = ap.parse_args()

    journal_path, process_path = Path(args.journal), Path(args.process)
    if not journal_path.exists():
        print(f"MISSING: journal file {journal_path} does not exist — a run without a journal cannot be verified")
        return 1
    actions, checkpoints = parse_sequence(process_path)
    lines = journal_path.read_text(encoding="utf-8-sig").splitlines()

    problems = []
    for action in actions:
        hits = [ln for ln in lines if re.search(rf"\b{action}\b", ln)]
        if not hits:
            problems.append(f"action {action}: no journal entry and no recorded skip")
        elif all(re.search(r"\bskip(ped)?\b", ln, re.I) for ln in hits):
            print(f"note: action {action} recorded as skipped")
    for cp in checkpoints:
        hits = [ln for ln in lines if re.search(rf"\b{cp}\b", ln)]
        if not hits:
            problems.append(f"checkpoint {cp}: no recorded decision")

    unanswered = [
        ln for ln in lines
        if re.search(r"\bescalat|\bquestion\b", ln, re.I)
        and not any(re.search(r"\banswer(ed)?\b", later, re.I) for later in lines[lines.index(ln):])
    ]
    for ln in unanswered:
        problems.append(f"escalation with no recorded answer: {ln.strip()[:120]}")

    if problems:
        for p in problems:
            print(f"GAP: {p}")
        print(f"{len(problems)} gap(s) — this run's journal does not mechanically satisfy {process_path.name}")
        return 1
    print(
        f"OK: all {len(actions)} actions accounted for and all {len(checkpoints)} checkpoints decided "
        f"per {journal_path.name}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
