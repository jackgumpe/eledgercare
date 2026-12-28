# Eleven routed layers saved 56 seconds over the previous engine on 48 pages

**The all-layer engine finished the synthetic register in 231.715 seconds on average, or 4.827 seconds per page.** That saved 56.120 seconds against the retained Linux engine and 93.354 seconds against stock. Every three-page group improved on both passes. All 96 generated window records and all six joined documents matched the original stock bytes.

The speedup came from changing the execution of Unlimited OCR 2. The weights, tokenizer, attention policy and sequential decoder stayed fixed. The scope is one preloaded RTX 5070 Ti worker on Linux and two passes per engine over one register. The measurement includes setup and disposal of graphs for every document.

## Did a single-layer result survive full generation?

[WP-0110](../WP-0110/findings.md) showed an advantage for three custom linear projections in one routed layer after generation. That experiment timed a different operation and comparator. Here **Stock** is the original model. **Router** is the previous WP-0092 engine with completed block reuse, ordered Entmax and persistent attention router graphs. **Eleven** adds the new routed expert path to Router. The [frozen protocol](../../coordination/WP-0111/plan.md) specifies the computation, clocks and admission rules.

| Engine | First pass (s) | Second pass (s) | Mean (s) | Seconds per page | Pages per minute |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stock | 329.059 | 321.078 | 325.068 | 6.772 | 8.86 |
| Router | 281.515 | 294.154 | 287.835 | 5.997 | 10.01 |
| Eleven | 230.917 | 232.513 | 231.715 | 4.827 | 12.43 |

For baseline $a$ and candidate $b$, divide mean whole-document seconds $\bar T_a$ by $\bar T_b$ for the speed ratio. The fraction of time removed is $1-\bar T_b/\bar T_a$. Each document contains 48 pages. The displayed rates use $48\cdot60/\bar T$ and seconds per page use $\bar T/48$. Use unrounded nanoseconds for all decisions.

| Candidate against baseline | Savings in blocks 1 and 2 (s) | Mean saved (s) | Larger repeat spread (s) | Time reduction | Speed ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Eleven against Router | 50.598, 61.641 | 56.120 | 12.639 | 19.50% | 1.242× |
| Eleven against Stock | 98.142, 88.565 | 93.354 | 7.981 | 28.72% | 1.403× |
| Router against Stock | 47.543, 26.924 | 37.234 | 12.639 | 11.45% | 1.129× |

Block one ran Stock, Router, Eleven. Block two reversed that order. The primary result clears both conditions. Each paired saving is positive and their mean exceeds the larger absolute change between repeats. Both secondary comparisons also clear those conditions. Stock-to-Eleven time reduction uses the direct comparison. Adding the two component percentages would mix denominators.

These are fresh measurements made under one clock. Costs include per-document graph creation and disposal, rendering, generation, checks between windows and the final joined write. Model load, initial warm-up, qualification and between-document allocator reset precede the clock. The 37 minute 39 second supervised series includes those separate activities and all six passes.

## Did one dense group account for the saving?

Pages 4–6 account for 2,878 of 6,105 generated tokens, or 47.1%. They are one of 16 equal-sized page groups. Window time starts before rendering and ends after window publication and synchronization.

| Window population | Stock (s) | Router (s) | Eleven (s) | Saved over Router (s) | Eleven seconds per page |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dense three pages | 149.651 | 129.736 | 105.422 | 24.314 | 35.141 |
| Other 45 pages together | 174.267 | 156.870 | 124.979 | 31.891 | 2.777 |

Eleven saved 18.74% of Router time on the dense group and 20.33% on the rest combined. Across the individual groups it saved 15.22% to 26.39%. Each cleared the paired rule. The two window rows omit time between them and outside the window clocks. For Eleven, the remaining mean is $231.715-105.422-124.979\approx1.314$ seconds. That difference includes supervision as well as setup and teardown. A group average cannot identify the latency of any one page.

## What stayed exact?

For each routed layer, a row selects six of 64 experts. Each expert reads gate and up weights from its own bank, computes the native SiLU and product, then reads its own product for down. The custom dot products keep the tested FP32 accumulation order and BF16 boundaries. The existing shared branch, aggregation order, router inputs and native prefill remain intact. The signed-ID and uniqueness checks still synchronize each custom call. This comparison measures the entire replacement together.

- The two instrumented trajectories reproduced the earlier routes in all layers. Layer 1 also matched archived input, weight and output fingerprints. The other ten had fresh native captures. The kernel emission, cancellation and address controls passed. The 416 earlier error locations in layer 1 all matched native values.
- Per layer 2,070 natural rounds covered 3,469 physical rows. Sixteen forced rounds added 30 rows. Replaying all 1,413 pairs individually added another 2,826 row comparisons. With four 896-wide stages for six experts, one 1,280-wide stage for six experts and two 1,280-wide outputs, each row contributes $4\cdot6\cdot896+8\cdot1280=31{,}744$ BF16 words. There were zero differing words in $11\cdot6325\cdot31744=2{,}208{,}588{,}800$ comparisons. Those include repeated values. All 66 invalid cases were rejected and the following valid replays matched.
- Both Eleven documents used $11\cdot6105=67{,}155$ custom routed calls each, with 16 native prefills per layer. Each Router and Eleven document used $12\cdot6105=73{,}260$ attention router calls. All six passes matched ordered IDs, text, page order and the archived [stock document](../WP-0086/evidence/document-0.json). The [original score](../WP-0086/evidence/first-stock.json) covers 48 exact pages and 2,423 words. This tests preservation of that result. Accuracy on unseen forms is open.

## What did it cost in memory?

Duplicating the weights in 33 packed tensors added 4,620 MiB. All 2,112 component matrices matched the originals. Qualification held 22 graphs for one- and two-row calls together, with a peak reservation of 11,460 MiB. Actual generation built eleven one-row graphs and retained the twelve router graphs. Packing and expert graph capture together took 124.8 and 131.9 milliseconds across the two passes, already charged to document time.

| Allocator measurement in MiB | Stock | Router | Eleven |
| --- | ---: | ---: | ---: |
| Maximum live allocation in any window | 6,971.8 | 7,003.9 | 11,624.6 |
| Peak reservation during a pass | 7,120 | 7,178 | 11,824 |
| Remaining under the 12,288 MiB cap | 5,168 | 5,110 | 464 |

The maximum sampled worker footprint was 12,186 MiB including memory outside the allocator. Live allocation returned exactly to its starting value after qualification and both treated documents. Allocator reservations can remain cached. Only 464 MiB of allocator margin remained at the highest document peak. Long-context capacity, cold startup and concurrent requests remain untested.

## Decision and next discriminating check

Keep Eleven as the leading research engine for this workload. The data show a full-document saving in both orders. Two passes cannot estimate a reliable population interval. The original register repeats many short pages and resets each three-page request. It cannot show whether the gains persist when dense windows recur or when layouts change.

Next compare Router and Eleven on a fresh longer synthetic register with several dense groups separated by short runs. Keep the three-page request limit so the first question is persistence across windows. Record identical outputs, elapsed time, peak memory and allocation after cleanup. A missed identity check, a memory failure or a time saving that disappears on those groups would change the recommendation. Increasing context length is a separate question. No further run or production change is released here.

### Reproduction

Read the [plan](../../coordination/WP-0111/plan.md), [raw series](evidence/), [reconstruction](recount111.py), [separate arithmetic check](../../coordination/WP-0111/crosscheck.py) and [machine-readable summary](../../coordination/WP-0111/summary.json). Exact implementation `7d6a770aa8ea76e2b85cf52a6cd6bc603eac2515`, one-time release `2f554fc5f6b89f219a23e09015b3079edb850e66`, evidence `b3095ac7174fe98c733603bb0e2c700f7df8609a` and reconstruction `8f77006dfc6c2fbf4fb321791722ff1ffa3731c0`. These are chair findings before independent outcome review.
