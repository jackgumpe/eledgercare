# A bounded CPU check of early lookup

The [proposal](../../research/WP-0102/overlap.md) can hide at most the duration of the lookup under its fixed-cost assumptions. Measure its scale without GPU traffic. Use CPython 3.12 from the product root, one process, one issuer, no change to system scheduling. In [lookup.py](../../research/WP-0102/lookup.py), take the two one-follower audit records, one warm sweep each and six measured sweeps per window, alternating the first window. Pass the same incrementally grown list of committed IDs to the unchanged proposal, including calls that abstain. Stop on an unexpected prefix increment or different response. Report every sweep, median summed wall time and thread CPU time. Include clock overhead and exclude loading, history extension and checking. No subtraction of overhead, no outlier removal. Rerunning generates new clocks.

Compare each window’s summed wall times to its previous mean absolute gap for scale. Even complete overlap cannot recover more than the original lookup duration at fixed costs. If all sums are much smaller, deprioritize lookup as a standalone explanation. This result applies to the replay. A different live lookup cost or a second-order scheduling effect could change the conclusion. Keep raw clocks separate from the live records.

## Clarification after review

“Mean absolute gap” in the original plan meant **mean signed millisecond gap** between predictive and serial request times. The observed totals include the single faster predictive pair. For transparency, [verification](verification.md) also reports the mean of absolute differences and the unchanged scale decision. The original plan is preserved at `a045325a2cb9e4f5cbb31412cc5bad0efcb46876`.
