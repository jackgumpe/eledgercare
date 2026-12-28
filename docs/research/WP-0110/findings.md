# Completing down saved another 18.5–23.6% per routed round

**All three Triton projections were fastest on every changing sequence.** In the dense two-row workload the median time fell from 364.836 µs for packed native operations to 260.801 µs with custom gate and up, then to 199.260 µs with custom down as well. This last change also cut the measured incremental peak allocation by 58.209 MiB. All seven checked BF16 stages matched their native references.

These are measurements of **one routed layer** on one RTX 5070 Ti and two synthetic three-page histories. The candidates replayed saved inputs after generation. The unchanged Unlimited OCR 2 checkpoint generated the reference tokens. Neither new page times nor document speedups follow from these clocks. The experiment tests a new execution path and retains the learned weights.

## What changed in the expert?

A row selects six experts. Each expert has a gate and an up matrix, both mapping the same 1,280 inputs to 896 outputs. We retain the native SiLU activation, multiply by up, then apply the expert's down matrix to return to 1,280 outputs. The selected expert's slot determines which product to read. In the two-row case the same expert can occur twice with different products.

**Packed** stages selected matrices from a 420 MiB bank and uses one native linear call per slot. **Direct** stages them from the original expert tensors. **Both** is the [prior control](../WP-0109/findings.md) with custom gate and up, followed by native down. **Down** changes the last projection alone. **All** uses three separate custom calls. All three avoid staging selected weights when used together. The router and shared expert stay unchanged. [Kernel](down110.py) · [Replay](experiment110.py) · [Frozen mathematical argument and controls](../../coordination/WP-0110/plan.md).

For slot $s$ of row $r$ write $q=6r+s$. The starting product address is $896q$ elements from the base. Output starts at $1280q$. One warp computes each output, multiplying 896 BF16 input and weight pairs in FP32. Each lane accumulates 28 terms in increasing steps of 32. Merging across distances 16, 8, 4, 2 and 1 precedes a single BF16 rounding. Each column belongs to one residue class modulo 32, and each merge joins two disjoint groups. This accounts for every term. A different order can still lose a small term in a large cancellation. The evidence tests this particular order on this compiler, GPU and input set.

## Where would a silent error show up?

[The old grid](../WP-0107/findings.md) differed on 2,987 natural down outputs over 1,516 rounds when fed the **same native products**. We compare D00 to D10 in the [crossed record](../WP-0107/evidence/trial-10.json). Using the entire old path would also change the product and mix two causes.

| Window | Natural rounds | Physical rows | Down words | Old down errors | Down alone | All three |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Short w09 | 173 | 246 | 1,889,280 | 217 | 0 | 0 |
| Dense w02 | 1,897 | 3,223 | 24,752,640 | 2,770 | 0 | 0 |
| Total | 2,070 | 3,469 | 26,641,920 | 2,987 | 0 | 0 |

A concrete case is forced-one, row 0, slot 4, output 861 for expert 0. The old grid returned `0x380c`. Native, Down and All returned `0x380d`. We revisited 139 gate, 136 up and 141 down locations across 257 cases. Both uses of each matched, 832 of 832. These are intentionally selected failures. They do not estimate a population error rate.

- All five schedules passed 2,070 natural and 16 forced rounds, plus a separate split replay for each of 1,413 pairs. That gives $5(2086+1413)=17{,}495$ seven-stage comparisons. Each row contributes 31,744 BF16 words across gate, up, activation, product, down, weighted output and final addition. The full comparison count is $5(3499+2826)\cdot31744=1{,}003{,}904{,}000$ words including repeated uses. These observations share inputs. All 30 invalid routes were rejected and valid recovery matched.
- The live normalized PTX and full binary digests matched the reviewed compilations for both widths. The [build amendment](../../coordination/WP-0110/assignment.md#clean-build-amendment-for-007) resolved a scratch directory in the first cached binary's debug information before release. The executable section agreed across all builds.
- The [arithmetic test](probes110.py) covered 22 prior probes and 4,096 new cancellation triples with each placement of the unit. The old and proposed predictions differed on five probes and 2,748 triples. Native and custom each matched all 1,474,560 predicted words. The [address and store checks](stores110.py) found no discrepancies, retained poisons or guard changes in 38,534 launches, 471,444,480 output words and 2,466,176 guard words. Twelve experts received the full column sweep. The rest received spot checks.

## How much time did down save?

Median µs per routed round across ten passes over changing inputs. A pair counts as one round, including discarded proposals. The rightmost column compares the two separately measured medians, $100(1-T_{\mathrm{All}}/T_{\mathrm{Both}})$.

| Population | Rounds | Packed | Direct | Both | Down | All | Less than Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, single | 100 | 210.934 | 225.993 | 154.577 | 179.818 | 125.778 | 18.6% |
| Dense, single | 571 | 211.988 | 227.874 | 155.828 | 180.912 | 127.044 | 18.5% |
| Short, pair | 73 | 362.467 | 402.632 | 259.650 | 310.071 | 199.265 | 23.3% |
| Dense, pair | 1,326 | 364.836 | 404.365 | 260.801 | 312.190 | 199.260 | 23.6% |

Against **packed**, All used 40.1–45.4% less time, a **1.67–1.83× speedup**. Against **direct**, All used 44.2–50.7% less time. Down alone cut 14.4–14.8% from packed. On both paired sequences every schedule beat its own split replay. All cut 28.0–28.5% from running the two rows separately.

A win required every matched pass to favor the candidate and its median paired saving to exceed the larger of the two within-schedule ranges. Both quantities below are in µs per routed round. The primary comparison was All against Both.

| Population | Wins | Paired saving | Larger range | Decision |
| --- | ---: | ---: | ---: | --- |
| Short, single | 10/10 | 28.869 | 9.987 | faster |
| Dense, single | 10/10 | 28.759 | 2.755 | faster |
| Short, pair | 10/10 | 60.548 | 9.503 | faster |
| Dense, pair | 10/10 | 61.181 | 1.845 | faster |

For each pass, subtract the saving from down alone from the saving after gate and up. In µs per round this gives $I=(T_{\mathrm{Both}}-T_{\mathrm{All}})-(T_{\mathrm{Packed}}-T_{\mathrm{Down}})$. Positive means that down saved more with gate and up already changed. Unlike a difference of independent medians, this contrast pairs the four observations before summarizing.

| Population | Minimum | Median | Maximum | Positive passes |
| --- | ---: | ---: | ---: | ---: |
| Short, single | -9.550 | -2.166 | 6.618 | 3/10 |
| Dense, single | -2.893 | -2.420 | -0.870 | 0/10 |
| Short, pair | -0.977 | 7.782 | 17.047 | 8/10 |
| Dense, pair | 6.668 | 8.964 | 11.911 | 10/10 |

Dense single rows showed diminishing returns in every pass. Dense pairs showed a larger saving in every pass. The short histories crossed zero. These results argue against assuming a constant benefit per substitution. Launch overhead, access order and buffer lifetimes changed together. No one cause is isolated.

Repeating only the first input 32 times is a separate cache control. All still beat Both on each population. The advantage over packed reached 2.05× on repeated dense singletons versus 1.67× on changing dense singletons. Using only a repeated input would exaggerate the benefit there. The [complete results](../../coordination/WP-0110/summary.json) include all 100 timing decisions.

The order balances position and immediate predecessors within each mode. Cross-mode boundaries and longer cache histories remain possible influences. Each measured pass includes graph submission, input copies, validity readback, output retention and completion fences. Setup, route selection, the shared branch and the rest of generation are excluded. Timed routed outputs were checked outside the clock. The rule is descriptive and provides no statistical confidence guarantee.

## Why memory changed this time

All five isolated schedules started and ended at 6,837,998,592 allocated and 6,880,755,712 reserved bytes in both warm and measured cycles. The [isolated peaks](evidence/trial-9.json) include preparation and both graph widths, with the original model loaded. Allocation measures held tensors and reservation includes reusable allocator blocks. Driver pools are outside these figures.

| Schedule | Added source MiB | Added peak allocated MiB | Added peak reserved MiB | End allocated change, bytes | End reserved change, bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| packed | 420 | 478.444 | 500 | 0 | 0 |
| direct | 0 | 58.444 | 80 | 0 | 0 |
| both | 420 | 478.438 | 500 | 0 | 0 |
| down | 420 | 478.392 | 500 | 0 | 0 |
| all | 420 | 420.229 | 426 | 0 | 0 |

A selected-weight buffer spans $6R\cdot896\cdot1280\cdot2$ bytes, or $13.125R$ MiB for $R$ rows. Gate plus up left one such buffer live during native down. Replacing the last native projection removes that need. All avoids $39.375R$ MiB of logical staging against packed per replay. A two-width capture measures different storage lifetimes and allocator granularity, so this count cannot predict the 58.209 MiB peak difference by itself. All still needs **361.785 MiB more** peak allocation than Direct in isolation.

## Smallest next experiment

Qualify all 11 routed layers on the same captured histories before letting the new kernels supply generated tokens. Retain one-layer checks and compare each layer against its own native results. A single differing word, a missing layer or an unsafe peak rejects that configuration. Measure peak memory during capture and replay. Eleven duplicate banks alone would require $11\cdot420=4{,}620$ MiB, about 4.51 GiB. The first-layer result cannot establish whether the full capture fits. If duplication is the limit, test a no-copy weight layout separately.

A successful qualification would support a controlled end-to-end comparison with stock and the current engine on the same 48-page synthetic document. Keep exact tokens, page boundaries, peak memory and wall time as separate outcomes. The current result cannot be multiplied into earlier document speedups.

[Reader](recount110.py) · [Separate reconstruction](../../coordination/WP-0110/crosscheck.py) · [Mutation checks](../../coordination/WP-0110/negative.txt) · [Initial review](../../agent-reports/eld-owner-probe/WP-0110/004_2026-12-28_review_eld-owner-probe.md) · [Amendment review](../../agent-reports/eld-owner-probe/WP-0110/007_2026-12-28_review_eld-owner-probe.md). Source `782eeec0b9ea847eacdc53235e74d0dd04340855`, data `d360f29d9896fde0f9f8f603b5f673e89ca21e6f`, reader `bf2b21aab6d0f2adc756ebd20039b9927cdc7259`. No successor or product change released.
