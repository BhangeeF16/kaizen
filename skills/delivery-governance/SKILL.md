---
name: delivery-governance
description: "Use for the state contract of a delivery target — a capability or feature folder whose README carries a `## Status` block: reading a target's current stage/step/role/result before doing stage work, recording the result of a step (pass, pass_with_risks, blocked, failure) and deciding where it routes next, checking whether the README `## Status` block and `process-state.yaml` agree, or deciding whether a step's self-reported numeric score needs an independent blind re-score before a transition is finalized. Applies at every stage's entry and every transition, not one specific stage."
---

# Delivery Governance

This is a meta-skill: a rule that applies across every stage rather than belonging to one. Use it whenever a delivery target's state is read from or written to — its stage, step, role, result, and blocking questions — and whenever a step's self-reported score is about to be trusted without independent verification. The content below is read live from this plugin's own `skills/delivery-governance/delivery-governance.md` every time this skill runs, so there is no separate paraphrased copy anywhere for it to drift against.

## Delivery governance competency (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/delivery-governance/delivery-governance.md"`

## Instructions

1. Before doing any stage work on a target, read its current stage/step/role/result from its `README.md` `## Status` block (and `process-state.yaml`, when the conductor is installed and initialized against that target) exactly as the State Contract above defines the format — six bold-labeled bullets in the stated order, `Blocking Questions` as an inline YAML-style list.
2. Where the conductor is installed and initialized against a target, treat `process-state.yaml` as authoritative and the README block as a generated projection — never hand-edit either one directly; both are written together by `orchestrate transition`. Where it is not installed or the target hasn't been initialized, update both records together, by hand, in the same change.
3. Before finalizing a transition on any gate that routes on a numeric score (`code_review`, `verification`, or any stage whose `gate_defaults` define `minimum_score`/`preferred_score`), apply the Blind Re-Score practice above: dispatch a findings-only role agent, then separately dispatch a `team_lead`-role agent with only those findings — never the diff, never the original self-report — to independently produce the score, transition decision, and residual risk statement. Do not collapse both jobs into one agent; that reintroduces exactly the role-boundary violation the practice exists to prevent (see the Worked Example above for a real instance of this correction).
4. If a blind re-score's transition decision genuinely differs from the original self-report, do not silently keep the more favorable one — route to `on_material_unknown` or hold for manual review, and record the divergence. Check the gate's real `transition_defaults` before assuming a differing score changed the destination; two different scores can still route to the same next stage.
5. For any target under `product-knowledge/capabilities/`, use the `.delivery-status.yaml` sidecar-file convention described in the State Contract above (lowercase `snake_case` keys) instead of an inline README `## Status` block — that repository is independent of cross-repo orchestration vocabulary. Do not run `orchestrate init`/`transition`/`run-step` against such a target until the conductor itself is taught this exception, per the caveat recorded above.
6. If you are re-reading this skill after `skills/delivery-governance/delivery-governance.md` changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for how delivery state is read and written in this workspace.
