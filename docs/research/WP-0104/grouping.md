# Can two rows share expert weights without sharing their answers?

**First compare adjacent singleton calls with width-two calls using the same routes.** A repeated expert could benefit from recently accessed weights even at unchanged width. A batch could save launches but change rounding. Counting shared experts alone cannot choose between them.

[WP-0103](../WP-0103/findings.md) found that serial A finished first in all eight triples. C reused the checked position but still lost clearly on dense. Short stayed unresolved. P, the original predictor, remains a control because the gain from C over P was unresolved on both windows. The saved attention routes do not tell us the expert selections.

## Three competing schedules

In [P](../WP-0100/transaction.py#L63-L88) and [C](../WP-0103/checked.py#L30-L62), the tentative attention row needs the first cache update. Both normalized inputs exist together afterward. Change only the routed expert calls there. Keep layer zero dense. At layers 1–11 run each gate separately at width one. First control for returning both 64-entry count vectors together while preserving native row order. This may delay the first expert. Use that same return and packing for the competing schedules.

| Schedule | Work on an expert selected twice | Why it might win or fail |
| --- | --- | --- |
| Adjacent singletons | Call the original expert on row zero then row one, each at width one | Nearby weight reads may hit cache. All twelve calls remain. |
| Selective batching | Call that expert once with two rows. Keep unpaired calls unchanged | If m experts are common, twelve evaluations use 12 − m calls. Kernel choice and reduction order may change. |
| Shared weight tiles | In a custom implementation of each linear map, load a weight tile once and advance two independent accumulators | Pursue if reuse matters and the batch changes bytes. Matching the native accumulation and conversion order is an open obligation. Scrap it if extra registers or spills consume the gain. |

The [three expert matrices](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L503-L519) contain 3 × 1,280 × 896 BF16 entries. One complete read represents 6,881,280 bytes. Even a perfect second use may save no external traffic if the weights already reside in cache. Preserve intermediate rounding between projections, SiLU, multiplication and output.

## Which row gets which result?

The [gate](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L553-L627) uses FP32 linear scores and softmax, greedy unsorted top six, unit scaling and no renormalization under this [configuration](../../../research/astra/sources/hf-config.json.txt). Keep actual ordered IDs and weight bytes, including ties at the cutoff. A fresh tie break can substitute a different expert with the same weight.

For row j in {0,1} and gate slot s from 0 to 5, assign destination q = 6j + s. Let e(q) be its expert ID. Sort destinations by (e(q), q) into permutation π. At packed index k gather the 1,280-component input of row floor(π(k)/6). Group equal IDs. Scatter output k to π(k). Each destination occurs once, so for pure rowwise experts it receives exactly its original expert applied to its original input. Distinct IDs within a row bound group size at two. A histogram alone loses destinations.

Rebuild each [native reduction](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L790-L824) separately with shape 1 × 6 × 1,280. Cast to weight dtype, multiply by original slot weights, sum along slots, cast back and add the unchanged shared expert module. Preserve the native residual. Algebra does not guarantee bytes. In FP32, adding 1 to 2²⁴ before subtracting 2²⁴ gives zero under nearest-even rounding. Cancel the large values first and the result is one.

**Reject a swapped pair.** With two slots, inputs 1 and 2, routes (7,2) and (3,7), expert output 100x + ID and weights (2,1)/8, the two numerators are 316 and 613. Swapping only the two outputs of expert 7 gives 516 and 513. Even a discarded draft corrupts the retained row. Combining grouping with paired returns is legal if both count vectors survive. Pooling counts and assigning outputs by expert alone is unsafe. Keep [guards and callbacks](../WP-0103/probe.py#L119-L182) serial. Install speculative state only on a continuing match.

## How much overlap would suffice?

For one request let T be mean predictor time in ms, G its mean excess over A, D serial decisions after the prompt, B guesses and X discards including first-row stop. All measured windows have B > 0. Suppose an equal exposed singleton cost c accounts for fraction f of T across 66(D + X) routed calls, including abstentions. Then c = fT/[66(D + X)]. If a shared call costs βc and mean intersection across all 11B attempted layer pairs is m̄, saving is

    11 B m̄ (2 − β)c − K

where K is net added scheduling, transfer, packing and cleanup time in ms. For adjacency substitute the cost ratio of the two consecutive calls for β. Beating A requires that saving to exceed G. With K = 0, this requires f(2 − β)m̄ > 6(D + X)G/(BT).

| [Observed budgets](../../coordination/WP-0103/budget.json) | D | B | X | Right side for C | For P |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short | 210 | 73 | 36 | 2.404 | 2.442 |
| Dense | 2,878 | 1,326 | 345 | 1.149 | 1.350 |

Illustratively, with f = 0.5 and β = 1.25, dense C needs mean overlap above 3.064. Three loses, four wins. Short C would need above 6.410, impossible. These parameters are unmeasured. Variable cost or overlapping work requires direct paired clocks. If device scheduling also improves A, subtract its measured saving from prediction's saving before comparing with G.

The schedules can also reverse rank. Suppose adjacency costs 1.75c per common expert and batching costs 1.5c but adds 0.75c per attempted layer pair for packing. Batching then gains (0.25m̄ − 0.75)c per layer pair over adjacency. At two common experts prefer singletons, at four prefer batching. This illustration uses different overheads from the table.

## Smallest separating test

Collect actual ordered choices and weights for both windows, including every miss. Replay identical layer inputs under the separate, paired-return, adjacent and batched schedules in both orders. Include disjoint routes as a negative control and full overlap as a stress case. Compare bytes at every restored slot, weighted reduction and layer output. Reject any mismatch. With zero overlap, both grouping schedules must perform identical singleton work. Investigate timing differences there before crediting reuse.

Prefer batching only for a repeatable net win over adjacency. If adjacency alone helps, keep width one. If neither helps or overlap is scarce, compare dispatch on both A and prediction or test a projection independent of routing. Before a speed claim require matched full requests through synchronized cleanup, all original audits, stops and recovery, separately by window. A failed control leaves the result unresolved. Count all attempts and reject incomplete candidates. No live test is released.

[Offline checks and source pins](../../agent-reports/eld-rd-carbon/WP-0104/001_2026-12-28_research_eld-rd-carbon.md)
