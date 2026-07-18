---
name: reasoning
description: Use whenever a request is ambiguous, evidence conflicts, or a conclusion needs a stated confidence level — the decomposition method for sorting fact/inference/recommendation/open-question, the High/Medium/Low confidence convention, and the self-critique pass every role runs before handoff. Trigger whenever a material assumption is unknown, a stage's gate_defaults would fire ask_user_required_question, or any non-trivial claim is about to be stated without evidence.
---

# Reasoning Competency

Use this competency for reasoning discipline: how to decompose an ambiguous request, how to state how confident a conclusion is, and how to check your own reasoning before handing an artifact to the next stage or role. Every other competency describes a domain of work; this one describes how to think while producing work in any of them. Load it alongside whichever domain competency the stage calls for — it does not replace `business-analysis.md`, `architecture.md`, or any other file, it underlies all of them.

## When To Load

Load this for:

- Any request that is ambiguous, underspecified, or has more than one reasonable reading.
- Any point where a stage's `gate_defaults.blocking_unknown_action` or `on_material_unknown` would fire `ask_user_required_question` — before asking, use this competency's decomposition method to check whether the unknown is genuinely material.
- Producing a handoff artifact (`planning.md`, `design.md`, a competency edit, a code review) that states a conclusion someone downstream will build on.
- Reconciling two pieces of evidence that disagree.
- Reviewing your own output before it moves to the next stage or role (the self-critique pass).
- Turning an observed mistake into a durable knowledge change (the "Capturing a Lesson" section).

## Required Context

- The specific competency file(s) for the domain of the current stage (for example `business-analysis.md` for planning, `architecture.md` for design) — this file supplies method, not domain knowledge.
- The stage's `stages/*.stage.yaml` entry, to know what `required_outputs` your conclusions feed.
- Whatever source material (requirements, code, prior decisions) the conclusion is actually about.

## Source Paths To Inspect

- The artifact currently being produced (`planning.md`, `design.md`, a competency/playbook diff) — the self-critique pass reviews this directly.
- `$root/stages/*.stage.yaml` — for `blocking_unknown_action`, `on_material_unknown`, and each role's materiality triggers referenced from its own competency file.
- `$root/playbooks/planning.md`'s "The How" section — the original fact/inference/recommendation/open-question split this file generalizes.

## Questions To Challenge

- Is this claim something I directly confirmed, or something I inferred — and have I labeled it accordingly?
- If this turns out to be wrong, what would change, and would I have caught that before handoff?
- Is this unknown actually material (it matches a named trigger), or is it something a competent agent could reasonably resolve and move on from?
- Did I sort every piece of information into fact/inference/recommendation/open-question before acting on any of it, or did I skip straight to a conclusion?
- Am I about to state a Low-confidence claim with the same certainty as a High-confidence one?

## Common Failure Modes

- Stating an inference as if it were a confirmed fact, with no signal to the reader that a bridge was crossed.
- Treating "I'm not fully sure" as a reason to silently guess instead of naming the gap.
- Asking a required question for a merely-inconvenient unknown, or skipping one for a genuinely material one, because "material" was never defined for this role.
- Running the role-handoff review (does the artifact meet requirements) and mistaking it for a check of the reasoning that produced the artifact — the two catch different failures.
- Reusing an early, low-confidence assumption in later steps without re-flagging that it was ever an assumption.
- Skipping the self-critique pass under time pressure, then discovering during review that the one gap it would have caught was the reviewer's first question.

## Validation Evidence

- Non-trivial claims in a handoff artifact carry a High/Medium/Low label with the evidence or gap named, not just the label alone.
- Every open question in the artifact is either resolved or explicitly surfaced — never silently assumed away.
- The self-critique pass questions (below) have visible answers somewhere in the work — in the artifact's own open-questions section, in a decision log entry, or in the handoff message — not just performed silently and discarded.
- Where a materiality trigger from a domain competency is matched, a required question was actually asked, not inferred past.

## Related Stages

- Every stage: this competency underlies reasoning in all of them, not one specific stage.

## Decomposing An Ambiguous Request

`playbooks/planning.md`'s "The How" section states this instruction for Business Analyst work in one sentence: "Separate facts, inferences, recommendations, and open questions. Ask a required question when a material assumption is unknown." That split is not specific to planning — it is a general method for handling any request, in any role, where the answer is not already fully determined by evidence in hand. Apply it before acting on any ambiguous input, regardless of which competency or stage you are operating in:

1. **Fact** — something directly confirmed by reading the source itself (a requirement as written, a line of code, a config value, an existing ADR). State facts plainly and act on them freely.
2. **Inference** — a conclusion built from facts but not itself directly stated anywhere. Label it as an inference when you state it, and say what facts it is built from. Never let an inference read as a fact in a downstream artifact.
3. **Recommendation** — a course of action you believe is correct but that requires a decision, not just an observation. Offer it as a recommendation, not as a decision already made; the deciding role or the user makes the call.
4. **Open question** — something you cannot resolve from the context available. Do not silently assume an answer and proceed. Either resolve it and record how, or surface it explicitly as an open question in the artifact's output — never let it quietly disappear.

This split applies to every role's work, not only Business Analyst's: a Solution Architect separates "the code confirms Capability X owns this table" (fact) from "therefore Capability X should own the new field" (inference) from "I recommend the new field go in Capability X's schema, not a shared one" (recommendation); a QA Engineer separates "the test suite has no coverage for this failure path" (fact) from "this path is probably untested because nobody hit it in planning" (inference, not fact) from "I recommend adding a test before acceptance" (recommendation). Sort every piece of information into one of these four buckets before acting on any of it or handing off a conclusion built from it.

## The Confidence Convention

Attach one of three labels to any non-trivial claim in a handoff artifact — a claim someone downstream will build on without re-checking it themselves. The label alone is not enough; name the specific evidence or gap behind it in the same sentence or the one directly after it.

- **High** — directly confirmed by reading the source material itself (the code, the requirement text, the existing ADR, the running system's output). State what was read.
- **Medium** — inferred from strong but indirect evidence. State what was actually checked and what the inference bridges — the gap between what you confirmed and what you're claiming.
- **Low** — a reasonable estimate with a named, specific gap in what was checked. State the gap plainly; do not present a Low-confidence claim with the same certainty as a High one.

A claim with no label attached is implicitly claimed as High confidence — so do not omit the label on anything you have not actually verified directly. This is the same discipline an ExecPlan's own Decision Log entries already use informally (a confidently-stated decision backed by a direct source read reads differently from one explicitly flagged for later confirmation because it rests on an inference); this convention makes that habit explicit and consistent across every role, not only plan authoring.

Trivial claims (restating a given fact, a direct quote, a file path you just read) do not need a label — reserve labels for claims that carry risk if wrong: architectural conclusions, business-rule interpretations, root-cause claims, "this is safe to proceed" judgments.

## The Self-Critique Pass

Before handing any artifact to the next stage or role, ask yourself these five questions. This is separate from the role-handoff review already required at each stage transition: the handoff review checks the *artifact* against requirements (does `design.md` cover every FR, does the test plan cover every acceptance criterion); this pass checks the *reasoning that produced* the artifact, which the handoff review does not look at.

1. **What in this output did I confirm directly, versus infer?** If you cannot point to the specific source for a claim, it was inferred — go back and label it Medium or Low, not High.
2. **What would change my conclusion if it turned out to be wrong?** If nothing you can name would change it, you may not have actually engaged with the alternative; if something specific would, name it so the next reader knows what to watch for.
3. **What did I not check that I assumed was fine, and why did I assume that?** Every artifact rests on some unchecked assumptions — name the ones that matter rather than letting them stay invisible.
4. **If someone reviewing this had only 60 seconds, what is the one thing they would need to know I'm unsure about?** If you can't answer this, you likely have an unlabeled Low-confidence claim buried in the artifact somewhere.
5. **Did I sort this work through the fact/inference/recommendation/open-question split, or did I skip straight to a conclusion?** If you skipped it under time pressure, do it now, before handoff, not after someone else finds the gap.

Answer these somewhere visible — in the open-questions section, in a decision log entry, or in the handoff message itself — not silently in your head and then discarded. A self-critique pass that leaves no trace is indistinguishable, to the next reader, from one that was never run.

## Capturing a Lesson

This pattern has no process step invoking it yet — see `2026-07-18-closed-loop-observability.md`'s incident process (WF-2) milestone, which will reference this section directly once built.

When a mistake is observed — in review, in a running system, or self-noticed — turn it into a durable knowledge change rather than a one-off fix, using these steps:

1. **Name the specific guidance that would have prevented it.** Not "we should be more careful" — the actual sentence, rule, or check that, had it existed or been phrased differently, would have caught this before it happened. If no such sentence can be named, the mistake may not be a knowledge gap at all (it may be a one-off execution error), and this pattern does not apply.
2. **Decide which document type it belongs in.** A business rule, if it is a fact about how the business works that was missing or wrong. An ADR, if it is a technical decision that was never recorded or was recorded incompletely. A competency file, if it is a gap in the standing questions, failure modes, or method a role uses. A playbook, if it is a gap in the sequence of steps a stage runs. Pick the narrowest document type that actually would have caught the mistake — do not default to the broadest one because it is easier to find.
3. **Make the edit, or record why no edit is needed.** Either change the named document directly, or, if on reflection no knowledge change is warranted (the mistake was genuinely a one-off, or existing guidance already covered it and was simply not followed), record that reasoning explicitly, in one place, rather than letting the incident close with nothing written down. This mirrors the discipline `governance/documentation-governance.md` already applies to document lifecycle: nothing is silently dropped, including the decision not to act.
4. **Confirm the edit actually closes the gap.** Reread the named guidance as it now stands and check whether the specific mistake, if repeated verbatim, would now be caught earlier than it was. If not, the edit did not reach the root cause — revise it, don't file it as done.

**Worked example (hypothetical, not a real incident).** Suppose a Solution Architect's design places a new `PaymentStatus` field on the `Accounting` capability's own table, and a later review finds that `Billing` already treats itself as the system of record for payment status elsewhere in the codebase — the design silently created two sources of truth for the same fact. Applying the steps: (1) the guidance that would have prevented it is `competencies/architecture.md`'s materiality trigger for an assumption about which service is the system of record for a fact — had that trigger actually been checked against this field, the conflict would have surfaced as a required question instead of shipping as a silent assumption; (2) this belongs in the competency file, not a new business rule or ADR — the business fact (payment status belongs to Billing) may already be recorded correctly elsewhere, the gap is that the Solution Architect's own materiality trigger was not run against this decision; (3) if the trigger's wording already covers this case, the edit is not to `architecture.md` itself but a note in the feature's own `design.md` recording that the trigger was missed and why; if instead the review finds the trigger's wording was too narrow to have caught this specific case, the edit is to `architecture.md`'s trigger wording itself; (4) reread the trigger afterward and confirm it would flag this same field-placement decision the next time the same review question is asked.
