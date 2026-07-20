#!/usr/bin/env python3
"""Records a blind-re-score result to the fixed on-disk location
`gate-orchestrate-transition.py`'s Milestone 3 check reads (see
`_blind_rescore.py`, the shared module both scripts use so the record's
shape can never drift between the writer and the checker).

Run this by hand (or from an orchestrating session) after actually
performing the blind-re-score practice `competencies/delivery-governance.md`
documents: dispatch a `code-reviewer`-role agent for findings only, then a
`team-lead`-role agent -- given only those findings, never the diff or the
original self-report -- for the score, transition decision, and residual
risk statement. This script does not run that practice itself (Milestone 3's
own Decision Log explains why: the gap was "nothing required one to exist,"
not "nobody thought to run one" -- a hook that only checks for the record's
existence, and a script that only records it, keep the same simple shape as
Milestone 2's check).

Usage:
  python3 record-blind-rescore.py --target <path> --stage <id> --step <id> \
      --score <0-100> --decision <on_pass|on_pass_with_risks|...> \
      --residual-risk "<statement>" --evidence "<thing reviewed>" \
      [--evidence "<another>" ...] \
      [--findings-summary "<short summary of code-reviewer's findings>"] \
      [--reviewer-role code_reviewer] [--scorer-role team_lead] \
      [--recorded-by "<who ran this>"]
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _blind_rescore  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", required=True, help="Target directory, same as orchestrate transition --target")
    parser.add_argument("--stage", required=True, help="Stage id the blind re-score was run for, e.g. code_review")
    parser.add_argument("--step", required=True, help="Step id the blind re-score was run for, e.g. review_disposition")
    parser.add_argument("--score", required=True, type=int, help="The team-lead-role agent's independent score, 0-100")
    parser.add_argument(
        "--decision",
        required=True,
        help="The team-lead-role agent's transition decision (e.g. on_pass, on_pass_with_risks)",
    )
    parser.add_argument("--residual-risk", required=True, dest="residual_risk", help="Required residual risk statement")
    parser.add_argument(
        "--evidence",
        action="append",
        required=True,
        help="What the code-reviewer-role agent actually examined (repeatable)",
    )
    parser.add_argument("--findings-summary", default="", dest="findings_summary")
    parser.add_argument("--reviewer-role", default="code_reviewer", dest="reviewer_role")
    parser.add_argument("--scorer-role", default="team_lead", dest="scorer_role")
    parser.add_argument("--recorded-by", default="", dest="recorded_by")
    args = parser.parse_args()

    if not (0 <= args.score <= 100):
        print(f"refused: --score {args.score} is not in 0-100", file=sys.stderr)
        return 1

    target_dir = Path(args.target).resolve()
    if not target_dir.is_dir():
        print(f"refused: --target {target_dir} is not a directory", file=sys.stderr)
        return 1

    record = _blind_rescore.build_record(
        target_dir=target_dir,
        stage_id=args.stage,
        step_id=args.step,
        score=args.score,
        transition_decision=args.decision,
        residual_risk_statement=args.residual_risk,
        evidence=args.evidence,
        reviewer_role=args.reviewer_role,
        scorer_role=args.scorer_role,
        findings_summary=args.findings_summary,
        recorded_by=args.recorded_by,
    )
    path = _blind_rescore.write_record(target_dir, args.stage, args.step, record)
    print(f"recorded blind re-score at {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
