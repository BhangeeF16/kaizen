---
name: plan
description: "Use when gathering requirements for a new feature or change — scoping a new capability, writing a PRD-style plan, extracting functional requirements/business rules/acceptance criteria from a request, resolving an open question before design starts, or promoting resolved requirements into the product's canonical knowledge. This is the Planning stage — it establishes problem, users, scope, requirements, business rules, and acceptance criteria. It does not do technical design, architecture, or implementation — for those, a later stage's skill applies once Planning has produced a passing readiness score."
---

# Plan

Planning establishes the problem, users, scope, functional requirements, nonfunctional discovery questions, business rules, acceptance criteria, assumptions, and required follow-up questions. Separate facts, inferences, recommendations, and open questions explicitly — do not let one masquerade as another. When a material assumption is unknown, ask a required question rather than quietly picking an answer and moving on; a plan that hides an unknown behind an assumption is not actually done, it is just optimistic.

Planning outputs — the plan document, the requirement register, and open questions — live with the feature being planned, not in this plugin. Resolved rows get promoted to their destination canonical-knowledge repository once every row has moved past `draft`/`questioned` to `resolved`; do not report a requirement as finished before that promotion step has actually run.

The exact step sequence, roles, gate thresholds, and per-step required inputs/outputs for this stage are defined below. This content is read live from this plugin's own `stages/planning.stage.yaml` every time this skill runs — there is no separate paraphrased copy of it anywhere, so it cannot silently drift out of date the way a hand-maintained summary could. Follow the step order, gates, and transitions exactly as shown below, not as summarized in the framing paragraphs above.

## Stage definition (live)

!`cat "${CLAUDE_PLUGIN_ROOT}/stages/planning.stage.yaml"`

## Playbook (live)

The following also governs this stage, including which of the steps above actually run depending on which larger process (if any) invoked planning, and the Inputs/Outputs/Not-Todo-List that scope what "done" means for this stage. It is read live from `playbooks/planning.md` for the same anti-drift reason as the stage definition above.

!`cat "${CLAUDE_PLUGIN_ROOT}/playbooks/planning.md"`

## Instructions

1. Identify which step of the sequence above applies to the current request. If this planning work is standalone (no larger process orchestrating it), run the full step sequence in order unless the playbook's Process Variants section above says otherwise for the situation at hand.
2. Execute the current step's `action`, using its `required_inputs`, and produce every item listed in its `required_outputs` — do not skip an output because it seems redundant or because the answer seems obvious; the register and status block exist so a later reader (human or agent) does not have to reconstruct your reasoning.
3. Respect every `security_checks` entry on `gather_requirements` — actors, tenant/resource scope, and abuse cases are part of Planning's job, not something deferred wholesale to a later security review.
4. When `blocking_unknown_action` or a step's own transition rule calls for `ask_user_required_question`, actually stop and ask — do not answer on the requester's behalf and continue.
5. Do not advance past `planning_review` (or transition to `design`) while any requirement-register row is still `draft` or `questioned`, and do not report planning as complete before `promote_to_product_knowledge` has actually run for every resolved row.
6. If you are re-reading this skill after `stages/planning.stage.yaml` or `playbooks/planning.md` changed, trust what you just read above over any memory of a previous run — that live content is always the current source of truth for this stage.
