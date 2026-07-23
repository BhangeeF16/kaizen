---
name: frontend-implementation
description: "Use when an approved frontend plan exists and the slice's UI work needs executing: implementing screens against the accepted API contract, mapping each screen to its endpoints, and validating visually or in a browser. This is the frontend_implementation action of the implementation stretch — one Agent-tool dispatch with subagent_type frontend-developer — dispatched in parallel with backend-implementation, in isolated git worktrees, when the kickoff task-distribution says the tracks are independent. Hard precondition: an approved frontend execution plan actually exists — its absence is a missing kickoff prerequisite, not a formality to skip."
---

# Frontend Implementation

Execute the approved frontend slice against the contract that exists — not the one the screen wishes existed.

## Dispatch

One synchronous `Agent`-tool call, `subagent_type: frontend-developer`. Before dispatching at all, confirm an approved frontend execution plan genuinely exists; if none does, treat that as exactly the kind of missing precondition the kickoff checkpoint exists to catch — ask, do not proceed. Parallel dispatch with backend-implementation follows the same rule as that skill: simultaneous worktree-isolated dispatch only when the kickoff task-distribution marks the tracks independent.

## Required inputs

- The approved frontend plan — including this track's own scope from the kickoff task distribution.

## Required outputs (all mandatory)

- UI/API contract mapping — which screen depends on which accepted endpoint, with missing fields recorded as open questions rather than silently filled in.
- Visual or browser validation of the implemented screens, covering happy, denied, empty, and error paths.

## Rules

- Do not expand scope beyond the approved slice.
- A screen needing a field the API does not provide is an open question, never a gap papered over client-side.

## Result

Report each required output produced (with its location), the result (pass / pass_with_risks / blocked / failure), and blocking questions as an explicit list (empty list stated explicitly).
