# WP-0102 / 005: Source and runtime review of the synchronization comparison

- Report path: `docs/agent-reports/eld-owner-probe/WP-0102/005_2026-12-28_review_eld-owner-probe.md`
- Reservation: INDEX.md WP-0102 /005 · Category: review · Author: eld-owner-probe
- Route: Claude Code, `claude-opus-5-6` as reported to me. Requested effort xhigh, actual effort not exposed.
- Session: `4a86e8f3-f57b-4dc7-91ba-b36a2f57a94c` per dispatch. Local tool output was stored under a different ID, `f730afc6-eae8-4639-bfc6-e03dcbebd99d`. The chair should reconcile the two.
- Timestamp: 2026-12-28T05:20:37Z, last observed clock
- Branch: `jackgumpe/eledgercare` review/wp-0102-runtime
- Inspected revision: `2750bca20bc5854e74b9ded1ee2c46ba5e18f842`, clean. This report is the only change.
- Status: accepted as an offline comparison, with one text correction · Next owner: eld-coordinator

## Disposition

**I accept the comparison and its order of work.** My first choice is the checked host position, tested by direct paired removal. This is not implementation or GPU approval. I authored none of the reviewed proposals.

## Source findings

**The position looks immutable on the inspected path.** The generator builds a fresh position tensor each step (`hf-modeling_unlimitedocr.py.txt:1191`). In the pair, row two receives a new `pos+1`. The score and attention code only slice, divide and compare the position, and the cache update never receives it. The observer keeps a reference and checks the values after the clock closes. That catches a lasting change but misses one that is restored.

**The 25 reads are not alike.**

| Read site in `transaction.py` | Per attempt | What follows |
| --- | ---: | --- |
| Entry, line 51 | 1 | Follows the wrapper's own scalar reads with only CPU lookup between, so little beyond read service can be saved |
| After row one, line 79 | 12 | The whole second attention submission, so overlap is possible |
| After row two, line 79 | 12 | In routed layers, only addition, normalization and the gate precede the next forced expert count |

**This answers Fable's open question.** Both expert counts in a routed layer come after both attention rows, so row one has no other forced value before row two. A read injected after serial attention resembles only the row-two sites. A cheap serial result therefore cannot rule out a gain from removal. This supports the chair's choice.

**Early lookup has almost nothing to hide behind.** `int(torch.argmax(logits))` at line 1176 already waits for prior work on that stream. Only two scalar uploads follow before the wrapper.

**Paired expert counts are feasible in source.** Both rows are normalized before the first expert call, and the inference gate is pure. Numerical equality remains untested.

## Concrete limitation

The proposed screen can detect a large gain but not a small one. The two dense predictive runs differed by 2.176 s, while the README's shifted-wait example saves 0.663 s. The short serial runs spanned 1.945 s against a 0.845 s mean gap. A flat result would not show that the reads are free.

## Corrections

1. **Text, not blocking.** In the early-lookup section, say that the preceding argmax has already drained the stream.
2. **Before any live release.** State the smallest effect the screen can resolve, and treat smaller differences as unresolved.
3. **Before any live release.** Record position values at all 25 sites in the untimed audits of the changed path, and show that they catch the injected fault. Keep them out of timed runs.

## Checks I ran

| Command | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at the revision above |
| `python3 -I -B docs/research/WP-0101/recount.py` | Status pass, 20 completed |
| `python3 -I -B docs/research/WP-0102/check.py` | All checks passed, tie points match the README |
| `python3 -I -B docs/research/WP-0102/lookup.py` | Outputs matched, median wall 1.268 and 73.477 ms, about 0.15% and 0.56% of the gaps |

## Gaps

- No tool call was denied. The README's byte diff was not run because piping was not permitted.
- The installed Transformers cache code is outside the tree and was not inspected.
- I traced the pair path by reading, which cannot exclude a stray device write.
- WP-0088 and WP-0098 were taken from supplied summaries.
- No wait has been measured. All savings remain hypotheses.

Publication by eld-coordinator, receipt pending.