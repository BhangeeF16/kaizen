---
name: delivery-governance
description: "Use for the state contract of a delivery target — a capability or feature folder whose README carries a `## Status` block (or a `.delivery-status.yaml` sidecar under product-knowledge/capabilities/): reading a target's current stage/step/role/result before doing delivery work, recording the result of an action or checkpoint (pass, pass_with_risks, blocked, failure) and deciding where it routes next, or checking that a state record and its evidence were updated together. Applies at every run's target resolution and every transition, not one specific stage."
---

# Delivery Governance

This is a meta-skill: a rule that applies across every delivery run rather than belonging to one action. Use it whenever a delivery target's state is read from or written to — its position, result, and blocking questions. The content below is read live from this plugin's own `skills/delivery-governance/delivery-governance.md` every time this skill runs, so there is no separate paraphrased copy anywhere for it to drift against.

## Delivery governance contract (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/skills/delivery-governance/delivery-governance.md"`

## Instructions

1. Before doing any delivery work on a target, read its current state from its `README.md` `## Status` block exactly as the State Contract above defines the format — six bold-labeled bullets in the stated order, `Blocking Questions` as an inline YAML-style list.
2. Update the state record and the evidence it describes together, in the same change set, by hand — state records have no mechanical writer since the conductor's retirement; a state record that outruns (or lags) its evidence is a defect.
3. At scored checkpoints, apply the `evidence-verification` skill per the Evidence Verification section above — do not reintroduce a blind re-scoring dispatch alongside it.
4. For any target under `product-knowledge/capabilities/`, use the `.delivery-status.yaml` sidecar-file convention described in the State Contract above (lowercase `snake_case` keys) instead of an inline README `## Status` block — that repository is independent of cross-repo orchestration vocabulary.
5. If you are re-reading this skill after `skills/delivery-governance/delivery-governance.md` changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for how delivery state is read and written in this workspace.
