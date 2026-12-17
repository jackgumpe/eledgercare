# How much page time can the CPU save?

[Read the research paper](host.pdf) · [Editable Typst source](host.typ) · [Input identities](../../coordination/WP-0063/inputs.json)

**Question.** Can a resident, ordinary-depth, batch-one Windows Baidu worker finish the same ledger page earlier? The measured difference between five stock reads and a sixth is 7.068 s. The first-to-last streamer span accounts for 7.063 s. Both groups used the same path. The archived clocks do not identify a positive recoverable saving.

**Decision after review.** Keep the native path. Hold both per-call rotary replay and the proposed two-page delay test. The profiled scalar reads expose different timing relationships and miss eleven earlier routing reads per forward. A plausible carryover term can bias the proposed comparison by more than its illustrative error allowance. Pages 9–11 reconstruct the rejected diagnostic, the error budgets and what would change the decision. No live test or implementation is selected.

The [original chair proposal](https://github.com/jackgumpe/eledgercare/tree/49c84359e539eb59bd61bb0e98551f2e37c8eddc/docs/research/WP-0063), [Opus source audit](claude/source.md), [Neon reconstruction](gemini/bounds.md) and [Fable submission](fable/memo.md) retain their original claims. See [Opus review 001](../../agent-reports/eld-owner-probe/WP-0063/001_2026-12-17_review_eld-owner-probe.md) and [Neon review 002](../../agent-reports/eld-math-reviewer/WP-0063/002_2026-12-17_review_eld-math-reviewer.md) for the objections that changed the paper.

## Reproduce offline

From the repository root with Python 3.12 and Git, run

```text
python -I -B docs/research/WP-0063/replay.py
```

An existing local clone must contain `287db652faf967524798ed21b44e5fc6cc62688f`. The script reads archived objects only. It checks the manifest, previously recorded IDs and bytes, six nested clocks, timing bounds, the profiled timeline under each calibration, matched bracket sums and synthetic counterexamples. The output consists of JSON written to standard output. The timing cases are algebraic, with no actual sleeps or model calls. The small-grid verification checks 4,472 feasible and infeasible inputs including signed noisy charges. The program checks the six scored readings against the WP-0015 dense reference in tree `64d6b584b6f458e633a1e862e0c59c9086e18664`. The separate Neon reconstruction includes warm-up. The program also enumerates 2,046 small schedules and tests the withdrawn decision rule on ten artificial inputs. No rule is calibrated for use. To typeset, compile `host.typ` with Typst 0.14.9 and its built-in fonts.

## Scope of comparison

The supplied Cloud Codex v0.1 is preserved externally. Its input, paper, code and output digests are recorded in the input register. This paper restates the necessary derivations. The chair's code uses the archived Git objects directly and does not depend on the external folder. Source inspection and arithmetic do not establish byte equivalence of a future replay, actual mask execution, readiness independent of request, or the speed of any other page.
