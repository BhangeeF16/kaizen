---
name: backend-implementation
description: "Use when an approved implementation slice needs its backend work executed: API/service behavior, command/query handlers, persistence, audit/outbox or event-publishing, and broker consumer/producer changes, with targeted validation alongside. This is the backend_implementation action of the implementation stretch — one Agent-tool dispatch with subagent_type backend-developer (db-administrator supporting for migrations/indexes/query plans) — dispatched in parallel with frontend-implementation, in isolated git worktrees, when the kickoff task-distribution says the two tracks are genuinely independent."
---

# Backend Implementation

Execute the approved backend slice — nothing adjacent, nothing extra. The slice and its boundaries come from the kickoff checkpoint's task distribution, not from this action's own judgment.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: backend-developer`, with `db-administrator` named in the prompt as the supporting lens for persistence, migration, and index concerns. When the kickoff task-distribution marks this track independent of frontend work, dispatch it and frontend-implementation simultaneously in isolated git worktrees per the `parallel-tracks` skill's mechanics; when the tracks are interface-coupled, keep them sequential with the contract-owning track first.

## Required inputs

- `implementation-plan.md` — including this track's own scope from the kickoff task distribution.

## Required outputs (all mandatory)

- Source or documentation changes, limited to the approved slice.
- Targeted backend validation — a build/test/smoke run proving the changed behavior specifically, or an explicit note why a run was not possible.

## Rules

- Do not expand scope beyond the approved slice; scope creep is a stop condition even when the extra change looks like an improvement.
- Do not skip validation because the build passes — a compiling change is not a validated change.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
