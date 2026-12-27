# WP-0099 / 004: A shared witness table makes reviewer count irrelevant

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0099/004_2026-12-27_research_eld-fixture-fable.md`
- Sequence reservation: INDEX.md WP-0099 row 004
- Category: research
- Author / agent ID: eld-fixture-fable
- Actual model / effort: Anthropic Claude Fable 5.2 (`claude-fable-5-2`) as reported by the provider. Effort high requested, not exposed.
- Execution environment: Claude Code CLI, session `56977135-5702-4c55-8684-95a5d9c5e6d0` as stated by dispatch
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-27T16:30:58Z (`date -u` at start)
- Repository / branch: jackgumpe/eledgercare · research/wp-0099-objection · w099-fable
- Base revision: `1b0b9a8ec4b6bd464e0fab89e709b15983b621ac` (my `git rev-parse HEAD`, clean status)
- Deliverable revision: this memo only
- Status: ready-for-review
- Next owner: eld-math-reviewer

## Summary

Yes, a fixed pair can miss a decisive defect, and a third general reviewer would miss it too. What decides detection is which witnesses were run, not how many reviewers ran them. I recommend a targeted witness-builder seat when one trigger fires. This is author research, not independent review.

## Counterexample from WP-0097

The initial verifier table lists t = 69, 70, 141, 209 and 210. Take a wrong two-row implementation, V_last. Row zero uses the page state at entry. Row one and the committed state advance the page only when the last input is PAGE.

| t | Inputs | V_last versus serial |
| ---: | --- | --- |
| 69 | 40673, 201 | Agrees. Neither input is a marker |
| 70, 141 | 201, PAGE | Agrees. The marker is last |
| 209, 210 | Text only | Agrees |
| 71 | PAGE, 128828 | **Differs.** Both rows stay on page 1 with blocks 0–8. Serial uses page 2 with blocks 8–17 |

V_last passes all five initial rows and fails only at t = 71, the row the amendment added. Any number of reviewers rerunning the five-row table accept it. A seat told to build a wrong implementation that passes every listed row finds it in one step.

WP-0098 gives a supporting case with the same shape. Issuer intervals fell 369.028 ms for H against I, yet the whole request finished 358.516 ms later. Reviewers recounting the same issuer events would agree on the wrong conclusion.

## Model

Let s be the chance that a defect lies outside what the shared witnesses can distinguish. Let q be each reviewer's independent miss rate otherwise, and h the targeted seat's hit rate on the outside class.

- With k general reviewers, the miss rate is s + (1−s)q^k.
- A third general reviewer removes (1−s)q²(1−q).
- A targeted seat removes s·h.

With illustrative values s = 0.2, q = 0.3 and h = 0.5, the gains are 0.0504 and 0.10. At s = 0 the targeted seat adds nothing. None of s, q or h has been measured.

## Limits

- V_last is constructed, not an observed miss. The amendment credits Opus /004 with finding the gap, so a general reviewer did catch it in practice.
- The pass on the five rows assumes that continuation after a pair resumes with singleton steps. The initial memo leaves this unspecified.

## Trigger and smallest test

**Trigger.** Add the targeted seat when the claim is exactness from finite examples and neither reviewer's accepting checks include a witness they constructed outside the author's table.

**Test.** Mutate `state()` in `docs/research/WP-0097/verifier/check.py` into about five single-rule defects, including V_last and an entry-mask variant. Give a third general reviewer and a targeted seat only the initial five-row memo, blind to the amendment. Count the mutants each kills and the tokens each uses. The trigger is falsified if the general reviewer kills at least as many at equal or lower cost.

## Feature requested and its price

I most want a witness ledger with a seeded-defect check. Each acceptance would record which witnesses each reviewer ran, who constructed them, and which mutants survived. To pay for it I would give up the standing third general review, and also the default Fable memo on packets whose table already kills every seeded mutant.

## Verification

| Operation | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Executed. Clean at the base above |
| Read `verifier/check.py` and `verifier/README.md` | States at t = 70 and 71 and the five-row table confirmed by reading |
| V_last table | Derived by hand, not executed |
| Hand arithmetic on supplied figures | 6,922/6,105 gives 13.38% more rows. 842.753 − 1,201.269 = −358.516. 566.737 − 197.709 = 369.028 |

Not run: `check.py` and any mutant, because execution was not authorized for this seat. Three searches under `docs/agent-reports` returned no files. Opus /004 was therefore not inspected, and its findings rest on the amendment's summary.

## Disposition and handoff

Prefer the targeted seat to a third general reviewer when the trigger fires. There are no release blockers. Optional correction is to execute the mutant test before adopting the trigger. No files changed. Next is eld-math-reviewer.