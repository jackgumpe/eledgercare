# A second Triton projection saved another 13.8–20.5% per routed round

**Does the up projection still help once gate is already faster?** Yes, on all four changing sequences. Both substitutions together beat gate alone in all ten passes for each sequence. The smallest median paired saving was 24.637 µs. The two substitutions also cut median time 24.1–28.4% from packed and 29.9–35.5% from direct. All five schedules matched every checked stage. The direct schedule still used about 420 MiB less incremental memory.

These are first-layer shadow replays on **one RTX 5070 Ti, one checkpoint and two synthetic three-page windows**. No new output entered the decoder. This experiment measures neither complete generation speed nor accuracy on new documents. Each comparison uses fresh controls from this run. The gate clock itself changed between studies, so comparing a new time with an old time would conflate method and run.

## What the second call changes

A row selects six experts. Each expert applies two different matrices to the same 1,280 inputs, producing two vectors of length 896. It activates the gate with SiLU, multiplies by up, projects the product back to 1,280 values with down, then participates in the weighted sum and shared addition. Gate and up here are inside each selected expert. The router itself stays unchanged.

**Packed** copies the selected matrices from a contiguous bank before using native one-row linear operations. **Direct** performs those copies from the original 64 experts. **Gate** is [the previous fastest schedule](../WP-0108/findings.md). **Up** makes the same substitution on the other matrix. **Both** calls the unmodified [Triton kernel](../WP-0108/gate108.py) twice. Down remains native throughout. See the [new paths](projections109.py), [replay driver](experiment109.py) and [frozen proof, counterexample and protocol](../../coordination/WP-0109/plan.md).

For one output, stripe $s$ accumulates the FP32 products at columns $s+32h$ for $h=0,\ldots,39$, in that order. The 32 sums merge across distances 16, 8, 4, 2 and 1 before one BF16 rounding. Each column has a unique remainder modulo 32, and every merge joins disjoint groups. This accounts for all 1,280 products exactly once. The old grid rounded in a different order. In particular large opposite terms at columns 0 and 32 can cancel before the unit at 33 is added. Adding that unit to the negative large term first can lose it. The same ordering can transfer across matrices while producing very different results from different weights.

## Did the arithmetic transfer?

| Natural population | Rounds | Rows | Words per projection | Old gate errors | Old up errors | New gate errors in both | New up errors in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short w09 | 173 | 246 | 1,322,496 | 103 | 140 | 0 | 0 |
| Dense w02 | 1,897 | 3,223 | 17,326,848 | 1,552 | 1,661 | 0 | 0 |
| Both windows | 2,070 | 3,469 | 18,649,344 | 1,655 | 1,801 | 0 | 0 |

The [old grid](../WP-0105/evidence/trial-6.json) disagreed in 1,116 gate and 1,189 up rounds. Those sets overlap. The new single replacements and the combination each matched every tested word. The additional 16 forced cases contributed 30 rows and 161,280 words per projection. There the old grid had 24 gate and 16 up differences. Neither new projection had any.

- **Level of comparison.** Compare gate, up, SiLU, product, down, routed sum and final addition separately. Per schedule, these account for $3{,}499\times31{,}744=111{,}072{,}256$ BF16 words in ordinary replay. Every one matched. Including 1,413 split pairs per schedule, all $5(2{,}086+1{,}413)=17{,}495$ replays matched. All 30 invalid replays were rejected with valid recovery. [Seven-stage audit](evidence/trial-10.json)
- **Selected regressions.** All 139 previously differing gate and 136 up coordinates matched native with the corresponding single change and again with both. The 275 targets cover 219 distinct rounds because 56 rounds have both. At forced-next, slot 4, expert 5, up output 419, the old word was 0xb825. Native and both new uses returned 0xb826. The 550 readings retest known failures. They are dependent observations. [Previous coordinates](../WP-0107/evidence/trial-10.json) · [Verifier](witnesses109.py)
- **Diagnostic sensitivity.** The [live binary digests](evidence/trial-6.json) matched each other and the [offline build](../../coordination/WP-0109/compiled.json). The same kernel again passed the 22 panel probes, 4,096 cancellation triples and 33,410 store launches with intact guards. The prior order predicts different results on 2,678 triples. These are reused fixtures. Twelve experts received a complete synthetic column sweep and the others received selected columns. The inputs do not establish general agreement on signed zero, subnormals or arbitrary values. [Numerical probes](evidence/trial-7.json) · [Writes and guards](evidence/trial-8.json)

## How large was the second saving?

Each cell is the median of ten warmed passes in **µs per routed round**. Preserve the original input order within each population including discarded guesses. A joint pair counts once. Rotations and reversals balance ordinal positions. Every arm passed every prerequisite, every timed output matched after the clock, and no pass was dropped. The [clock records](evidence/trial-11.json) include copies, submission, validity readback, retained output and the completion fence. They exclude setup, route choice, shared branch and other decoder work.

| Sequence | Rounds per pass | Packed | Direct | Gate | Up | Both | Reduction from gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, single | 100 | 202.000 | 218.624 | 176.172 | 176.351 | 151.150 | 14.2% |
| Dense, single | 571 | 203.086 | 219.905 | 178.898 | 178.861 | 154.135 | 13.8% |
| Short, pair | 73 | 349.306 | 387.727 | 314.530 | 301.763 | 250.124 | 20.5% |
| Dense, pair | 1,326 | 353.957 | 392.146 | 309.104 | 306.127 | 254.135 | 17.8% |

Up alone reduced time 11.9–13.6% against packed, clearing the same screen in all four changing populations. The two separate substitutions are difficult to rank. Even on dense pairs, up beat gate in ten passes but its 2.645 µs median paired saving fell short of the 2.708 µs range. All four up-versus-gate comparisons remain unresolved. Both together won against **each** of the other four schedules under the declared rule in every changing population.

### A useful gain and a change in that gain are different questions

For one block let $P,D,G,U,B$ be the packed, direct, gate, up and both times per round. The primary saving is $G-B$, the standalone saving is $P-U$, and the change in the saving is $I=(G-B)-(P-U)$. Direct is a separate memory control. The win rule for a comparison requires positive paired savings in all ten blocks and a median paired saving above the larger of the two within-schedule ranges. The symmetric condition establishes a loss. All other comparisons remain unresolved. Percentages use the two marginal medians, so they need not reproduce the paired medians. The following table reports µs per round.

| Sequence | Median after gate | Larger range | Median alone | Larger range | Median change | Range of change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, single | 24.637 | 20.892 | 25.398 | 17.359 | -2.027 | -19.039 to 17.925 |
| Dense, single | 24.973 | 2.600 | 23.906 | 2.076 | 0.969 | -0.208 to 2.379 |
| Short, pair | 64.406 | 23.380 | 47.389 | 25.283 | 25.729 | -13.444 to 33.566 |
| Dense, pair | 55.083 | 2.566 | 47.408 | 2.708 | 7.976 | 5.457 to 10.528 |

On dense pairs, up saved more after gate in **all ten blocks**. For example, the medians of the two savings there are 55.083 and 47.408 µs. Subtracting those would give 7.675 µs. Computing the contrast separately inside each block gives a median of **7.976 µs**. On the other three changing sequences the observed change crossed zero. The short pair has the largest median contrast and also includes a negative observation. The experiment supports the additional gain everywhere tested. Only dense pairs show a consistent positive interaction among the changing populations. No general mechanism follows from these ranges.

**Pairing.** Joint execution beat two split calls for all five schedules on both changing pair sequences. For both projections together, short pairs fell from 327.338 to 250.124 µs and dense pairs from 333.746 to 254.135 µs, ratios of 1.309× and 1.313×. These are costs per pair. A discarded proposal may add no useful token.

**Repeated input.** Repeating the first round 32 times is a separate cache control. Both beat gate, packed and direct on all four repeated populations. Up alone against packed was unresolved in all four. Both against up was unresolved on repeated singletons. The [complete comparison table](../../coordination/WP-0109/summary.json) retains the remaining decisions. The rotations balance position. As /004 points out, they do not balance every predecessor. In most forward rotations up directly precedes both. A different cache history, graph overhead, buffer lifetime or arithmetic cost can contribute to the measured differences. No confidence interval or causal decomposition was estimated.

## Why peak allocation barely moved

In each replay the second substitution avoids staging another $6R\cdot896\cdot1280\cdot2$ bytes of selected weights for $R$ rows. Together the calls avoid 26.25 MiB of selected-weight copies for one row and 52.5 MiB for a pair. These are logical payloads. We did not count physical memory transactions. The kernel still reads the selected weights, and native down still needs a temporary buffer.

The [isolated allocator check](evidence/trial-9.json) started at 6,837,998,592 bytes allocated and returned to that level after every schedule. The additional peak was 478.444 MiB for packed, 478.441 MiB for either single replacement, 478.438 MiB for both and 58.444 MiB for direct. Both saved **6 KiB** against packed. Direct still saves about 420 MiB because it avoids duplicating the bank. The allocator test includes both graph widths. It excludes driver pools and is separate from the timing test, which keeps the comparison bank resident.

## Smallest next experiment

Use **both** as the speed control. Down is the last projection still staging a full selected matrix. [WP-0107](../WP-0107/findings.md#two-orders-recovered-from-the-gpu) also fit the native 32-stripe order at input width 896. The shape is different, with 28 products per lane and 1,280 outputs. Down reads each slot's own product vector. Reusing a single input row across the six experts would be wrong. Keep the two successful calls separate and test a down-only substitution and a three-projection schedule, retaining packed and direct. Recheck all seven stages and time against both within a single balanced run. One stage difference rejects that schedule. An unresolved gain would leave the separate gate and up schedule as the measured speed choice here.

A fused gate and up kernel would test a different hypothesis about launch overhead. Reading from the original experts would target the 420 MiB duplicate bank. Keep these alternatives separate so that a result can be attributed to the tested change. Whole-generation and longer-document validation remain open.

[Main reader](recount109.py) · [Second reconstruction](../../coordination/WP-0109/crosscheck.py) · [Altered-record tests](../../coordination/WP-0109/negative.txt) · [Source review](../../agent-reports/eld-owner-probe/WP-0109/004_2026-12-28_review_eld-owner-probe.md). Tested source `b2889c85853d48bd6b777ba37437bb34afcd16cc`, evidence `6b66fb47a34bebb23534ee45d4982ea1f10323f3`, reconstruction `0473572472fbd362ca4b0b8616d7fc08de58e0c7`. No successor or product change released.
