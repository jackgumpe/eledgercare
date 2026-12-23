# Does the long delay follow dispatch or the order of requests?

In [WP-0081](../WP-0081/findings.md), reading six expert IDs saved time in seven of eight pairs. One two-second loss in B, slot 12, on page two erased that saving. The next A also slowed. Reverse the timed order in a separate session so the same chronological slot now belongs to A. A repeated penalty in B at the same token positions would warrant isolating dispatch costs. An event at the same time in A would warrant checking common runtime conditions. The cause of an event can remain unidentified in either case.

## Fixed experiment

Apply the [WP-0081 protocol](../WP-0081/README.md) at `532f1618197ce7b67f548ad1755a5527a245ee69` in full except for order and the [new resource envelope](../../coordination/WP-0082/plan.md). This includes the [single-row proof and limits](../WP-0079/proposal.md#what-can-a-single-token-route-preserve) and [timing interpretation](../WP-0079/findings.md#what-would-a-miss-mean). Use the same [inspection window](../../coordination/WP-0082/rasters.json) with 827 prompt positions, 210 emitted IDs and stop. A reads 64 counts. B reads six selected IDs. Packing, order, inverse placement, shared results, full-refresh summaries and ordered Entmax remain fixed. Require the identical [inference worker](page_worker.py), native prefill, both page mask changes, 2,310 expert schedules, 13,860 expert calls and 2,520 attention visits per diagnostic. Compare every inspection output to [archived stock](../WP-0074/evidence/output-5.json). Keep one excluded warm-up, constructed cases, two excluded diagnostics and two matched excluded warm calls. Stop without a timing verdict on any invalid or missing slot, fallback, timeout or resource breach. No retries.

Use 16 complete requests in slots 5–20. The [order](series.py) is BA, AB, AB, BA twice. Each pair retains its order and saving $d=A-B$ in ns from rendering through restoration, durable output and final drain. Report $100d/A$ and the additive differences before first choice, through stop and after stop. Preserve the [decision](../WP-0077/series.py#L68-L102). For each consecutive two-pair block with savings $x$ in AB and $y$ in BA, use $q=(x+y)/2$ and $r=(x-y)/2$. Swapping the two complete pairs within a block to supply the inherited validator preserves $x,y$ by label. The swap is its own inverse. Restore chronology before attaching phase data. For example, BA saving 8 ms then AB saving 10 ms gives $q=9$, $r=1$ ms. Swapping A and B within a pair instead would corrupt the sign.

Require seven strict wins or more, at most one nonwin per order, four positive block means and their median $m>2\max(\mathrm{median}|q-m|,\mathrm{median}|r|)$. Reverse signs for slowdown. Equality misses. Otherwise unresolved. Require positive median decode block saving to corroborate a request pass. All pairs count. Keep the two series separate.

## A secondary test for recurrence

Adopt [Astra's design](../../agent-reports/eld-rd-carbon/WP-0082/001_2026-12-23_research_eld-rd-carbon.md) before timing. For choice timestamp $e_j$ in ns let $t_j=e_{j+1}-e_j$ for $0\le j<210$, including the final step to stop. Sum $t_j$ over [69,101), [101,165) and [165,197) as $L,M,R$. The middle spans positions 928–991. The left includes a page transition at 898. Count $C$ intervals in the middle strictly above 60 ms. Compare each arm with its paired counterpart. For the cost difference $\Delta$ of that arm minus the other, flag a concentrated delay only when

$$\Delta M\ge10^9\ \mathrm{ns},\quad \Delta(M-L-R)\ge10^9\ \mathrm{ns},\quad \Delta C\ge16.$$

The [reconstruction](report.py) stores B minus A for these costs. Negative differences of sufficient magnitude identify A. A constant or linear additive trend $a+bj$ cancels from $M-L-R$ because the two sides each cover 64 indices summing to 8,480. Changing every step from 45 to 65 ms adds 1.28 s in the middle and 64 long intervals, yet the adjusted difference is zero. A single two-second spike fails the count condition. Broad or curved trends can mask or mimic an event. These thresholds describe an episode resembling the old B12, which had 1.789 s raw excess, 1.601 s adjusted and 30 extra long intervals. They give no probability or causal guarantee.

Show all 16 calls and eight signed differences. Check slots 11–14 as a time sequence while retaining the original pairs 11/12 and 13/14. No flag leaves the original episode unexplained. The diagnostic never changes the primary result. Nothing here evaluates long documents, the entire stack against stock or OCR accuracy.

## Offline checks

Run `python3 -I -B docs/research/WP-0082/check.py`. The chair additionally runs `--torch-cpu` with hidden devices in the qualified environment. After publication run `python3 -I -B docs/research/WP-0082/report.py` and compare to the saved summary. The [assignment](../../coordination/WP-0082/assignment.md) keeps source and evidence reviews separate.
