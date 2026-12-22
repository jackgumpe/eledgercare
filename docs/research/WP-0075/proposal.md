# Is the Linux block selector the best next target?

**Measure selection and the full cost of preparing queries and keys on equal terms.** Keep the successful full-refresh cache. Our replay of the same clocks shows that including positional setup and rotation changes the ranking. In two three-page profiles the gap shrinks to 0.34 and 4.47 ms across 16 sampled positions. Whether selection actually takes longer with light monitoring remains open.

One candidate stands out within Entmax. It sorts scores already supplied in descending order. That fact supports an exact mathematical simplification under narrow assumptions. A measured benefit requires a separate comparison. A different shortcut, reducing the weighting window to the 12 returned slots, can change attention.

## What did the earlier clocks actually compare?

[WP-0074](../WP-0074/findings.md#where-the-remaining-time-went) ranked four proposed targets with full-refresh summary reuse active. Selection occupied 17.02–17.38% of the sampled host time. Weighting accounted for 53.02–53.85% of that selection interval. The earlier conclusion that selection deserves investigation before history holds on those lengths.

The comparison with query/key work depends on the question. The earlier study compared selection with projection and normalization alone. For an architecture decision we also ask what it cost to prepare the complete router inputs, including positional setup and rotation. This wider comparison is exploratory. Preparing the inputs and selecting blocks each span several operations. No single proposed change would remove either entire region.

The [clock sites](../WP-0074/series.py#L74-L95) and [callback](../WP-0074/comparison.py#L95-L128) give these half-open intervals in the [native file](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt). An endpoint means the line event before that line executes.

| Symbol | Work observed | Start → next boundary |
| --- | --- | --- |
| $S$ | Allowance, eligibility, top-M, weighting, validity and bias, through attention entry | 521 → 462 |
| $P$ | Indexer positional setup through query/key preparation, including intervening Python | 132 → 516 |
| $Q$ | Projection and normalization alone, including input sanitization | 367 → 372 |
| $W$ | Whole weighting call including threshold and square | 354 → 355 |
| $H$ | Both history updates | 509 → 132 and 516 → 520 |

For each detailed run sum end minus start over 12 layers at each of its 16 sampled hits. For those steps $I$, let $e_i$ be the time of choice $i$ and $T=\sum_{i\in I}(e_{i+1}-e_i)$ the total over all work. The shift is $T$ minus the median corresponding total in six ordinary cached runs of the same request. Numbers are milliseconds **per 16-hit sample**. Positive gaps mean the left side took longer. The [replay](check.py) reads 24 saved traces, rebuilds spans from their endpoints and reconciles the previous totals.

| Input and slot | $S$ | $P$ | $S-P$ | $S-Q$ | $W-Q$ | $S-H$ | Shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short 7 | 130.720 | 133.213 | −2.492 | 62.344 | 1.444 | 121.346 | 27.575 |
| Short 20 | 131.073 | 132.694 | −1.622 | 63.010 | 1.432 | 121.749 | 20.725 |
| Order 21 | 131.856 | 133.620 | −1.764 | 63.203 | 1.829 | 122.669 | 31.415 |
| Order 34 | 137.260 | 136.542 | 0.718 | 67.020 | 3.198 | 127.652 | 61.931 |
| Three pages 35 | 137.981 | 137.640 | 0.341 | 66.977 | 2.915 | 128.370 | 57.963 |
| Three pages 48 | 142.938 | 138.469 | 4.468 | 71.995 | 6.033 | 132.970 | 83.881 |

In slot 35, including setup and rotation adds about 66.64 ms to the comparator. That explains nearly the entire 66.98 ms lead over $Q$. The wider gap reverses sign on both short runs and one order run. None of the six $S-P$ or $W-Q$ gaps exceeds its absolute sample shift. The shift includes ordinary drift and monitoring. It cannot bound individual event errors, which may cancel or move between regions. These are host timings with outstanding asynchronous work. The previous six profiles do not isolate the second sort, prove equality of costs or predict page savings.

## Which operation is repeated?

For one layer and one decode query, the router chooses distant blocks and gives each chosen block a bias. [The caller](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L513-L529) scores the current query against summaries. Carry forward the [WP-0074 score, masking and refresh argument](../WP-0074/README.md#what-may-be-reused) at `2e8fb16c7afe6b18098795f01a5faf366394b68b`. A cached summary can stay constant while the query or the page changes. At response step 71 the page allowance switched from blocks 0–8 to 8–17 without rebuilding summaries. Reusing earlier scores, indices or weights on the strength of a cache hit would lack the same invariant.

### Selection and weighting

Let $p$ be the zero-based appended token position, $n=1+\lfloor p/32\rfloor$ the number of columns and $s_c$ the FP32 score for block $0\le c<n$. For these [router settings](../WP-0074/inputs.py#L118) the [selector](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L337-L362) computes remote set $R=\{c:s_c>-5\cdot10^8\}$ and intersects it with the current page allowance, or all columns when absent. Use that intersection as $C$ unless empty, in which case $C=R$. For $c\in C$ multiply $s_c$ by $128/\sqrt{128}$. Replace every other entry and any nonfinite scaled value with $-10^4$. Preserve membership separately. An invalid slot is a finite competitor in the arithmetic.

Take the largest $M=\min(16,n)$ entries in descending order with their original block indices. Denote the values by $v_j$ and the indices by $i_j$, using one-based rank $1\le j\le M$. The [native Entmax forward pass](../../../research/astra/sources/hf-dash_attention.py.txt#L764-L800) forms $z_j=(v_j-\max_i v_i)/2$ and sorts $z$ descending again to produce $u$. For each prefix of length $j$ it computes

$$
a_j=\frac{1}{j}\sum_{i=1}^{j}u_i,\quad
b_j=\frac{1}{j}\sum_{i=1}^{j}u_i^2,\quad
t_j=a_j-\sqrt{\max\!\left(0,\frac{1-j(b_j-a_j^2)}{j}\right)}.
$$

With $h=\max(1,\sum_j [t_j\le u_j])$, each prior is $w_j=\max(0,z_j-t_h)^2$. Preserve the comparison including equality, the support guard and the gathered threshold. Only now keep $K=\min(12,M)$. For the first $K$ ranks, set $d_j=[i_j\in C]$, $\ell_j=\log(\max(w_j,10^{-4}))$ and $\mu=\sum_{j\le K}d_j\ell_j/\max(1,\sum_{j\le K}d_j)$. Return ordered $i_j$, validity $d_j$ and bias $(\ell_j-\mu)/\sigma$ on valid slots, zero otherwise, with $\sigma=1$. A valid block may have zero prior. When no block is remote the equal sentinel values can get equal positive priors, yet all returned slots are invalid and their biases zero.

### A narrow identity and a tempting wrong shortcut

**Candidate for testing.** Use $u=z$ only on the already ordered decode path. For $i<j$, $v_i\ge v_j$. Subtracting one finite constant and dividing by two preserves this inequality. Sorting the resulting vector cannot change its sequence of real values. Its second permutation is discarded. Equal prefix sums and sums of squares give equal thresholds, support, priors and biases. The first selection and its indices stay untouched, including ties. This argument does not apply to arbitrary unsorted Entmax inputs.

On FP32 hardware require the same finite ordered values, layout, reductions, dtype, device, threshold comparison and downstream outputs. Signed zeros can compare equal despite different bytes. Tie order in the **first** selection can change which block is attended. Keep the max reduction, rank creation, sentinel slots, gather, prefill and backward paths unchanged. Test no other simplification in the same comparison. The [CPU observation](../../coordination/WP-0075/offline.md) saw identical bytes before and after the second sort in 499 constructed rows. It exercised the original operator. Actual GPU values and the cost of bypassing it remain open.

**Early truncation changes even a retained bias.** Consider 13 eligible scaled scores, one 1 and twelve zeros. The shifted vector is $0,-1/2,\ldots,-1/2$. With $m$ active entries, write $r$ for the common low score minus the threshold. Unit mass gives $(r+1/2)^2+(m-1)r^2=1$, hence $r=(\sqrt{1+3m}-1)/(2m)>0$. This is the full-support root of the prefix formula and both priors exceed the floor. Centering subtracts the same mean, so the high minus low bias is $2\log((r+1/2)/r)$. It is **2.471826** at $m=13$ and **2.424430** if only 12 participate. The last block can affect blocks we retain. This constructed case challenges a general shortcut beyond the at-most-ten image blocks per page in WP-0074.

## Which objections changed the choice?

[Opus](../../agent-reports/eld-owner-probe/WP-0075/002_2026-12-22_research_eld-owner-probe.md) pointed to a later [expert-count transfer](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L790) as a possible place where the host waits for earlier work. A readback can wait. The selector has no explicit drain, but that alone cannot tell us how much queueing or waiting occurred or where. I checked the [earlier stock activity trace](../../coordination/WP-0075/offline.md#retrospective-check-on-the-earlier-stock-trace) using its recorded clocks and unique launch IDs. Count a crossing if a kernel launched within a host interval ends strictly after its exit. Test the same end against entry to the next count read.

| WP-0069 stock, 96 intervals each | Launches per interval | Past own exit | Past next count entry |
| --- | ---: | ---: | ---: |
| Full selection | 55 | 11 / 5,280 | 0 / 5,280 |
| Full preparation | 54 | 19 / 5,184 | 0 / 5,184 |

That specific wait explanation finds little support in the historical trace. Only three selection intervals had any crossing. The [trace itself](../WP-0069/findings.md) coincided with a 52.16% longer window. The input, cache and hooks differed. Counts alone cannot tell us the untraced cost of an operation. Keep device attribution separate if a later experiment needs it.

[Fable](../../agent-reports/eld-fixture-fable/WP-0075/001_2026-12-22_research_eld-fixture-fable.md) proposed testing duplicate ordering first among exact changes. Its rough launch-cost estimate assumes similar cost per operation. Neither the historical launch counts nor the later host clocks justify a per-page prediction or establish why an operation costs what it does. Test deleting one sort in isolation before considering the separate maximum or rank vector. The earlier [combined fixed-vector test](../WP-0070/findings.md) fell short of its consistency threshold. No assumption that the entire Entmax call is redundant follows from sorted input.

[Neon](../../agent-reports/eld-math-reviewer/WP-0075/003_2026-12-22_research_eld-math-reviewer.md) independently recovered the full-preparation comparison and flagged the sentinel. For a constructed 17-column row with one eligible score of −884 and 16 masked entries, scaling gives about −10,001.32 on the eligible slot. The 16 sentinels at −10,000 all rank above it. Filtering them before selection would change the valid result. This example is in range of the score clamp. Its frequency is unknown. Neon and Fable also supplied examples of the K cutoff problem. We limit the claim to **can change** the retained biases. As Opus observed, equal scores can yield zero centered biases at either width even when the priors differ.

[Carbon](../../agent-reports/eld-rd-carbon/WP-0075/004_2026-12-22_research_eld-rd-carbon.md) would compare complete requests immediately with several changes together. Its strongest point is that even two equal spans could offer very different savings. A direct trial would measure the combined effect and would leave the cause of a win or loss ambiguous. The [incremental cache study](../WP-0073/findings.md) showed that separate effects can cancel. We take Carbon's paired scheduling objection seriously. The first detailed three-page run was actually 2.04 ms faster than its adjacent light control, while the last was 79.27 ms slower than its adjacent control. A single observed shift cannot price one callback. WP-0074 selected steps inside the callback. A timestamp count alone misses callback work on unsampled steps. Include that burden in the next design. A small gain would still leave its mechanism open.

## Smallest comparison that would change the decision

**Hypothesis.** On the three-page sequence with WP-0071 reuse, the whole selector takes materially longer than preparing the complete router inputs even when callbacks are reduced. The competing explanation is that the earlier apparent advantage depends on region definitions and the number of callbacks. The target is host elapsed time between choices in one configuration. A second question is whether weighting alone separates from projection.

Use the same frozen synthetic input, resident worker, cache resets, choice clock, output checks and stock reference as WP-0074. Turn off unrelated detailed sites. Keep the model, weights, observer and math fixed. Include the 16 previously sampled hit positions 1, 15, 28, 43, 56, 71, 84, 97, 112, 125, 140, 153, 167, 181, 194 and 209, including both changes in page eligibility. Include all 12 layers. Do not synchronize at inner boundaries. Use the common choice clock to arm only the selected steps. Charge any arming, disarming, rejected callbacks and waits to the request and account separately for their counts. If a tool still dispatches hooks on unsampled steps, disclose and count those too. Verify per-step site order, region nesting and exact counts.

| Run | Additional markers per sampled layer | Question |
| --- | ---: | --- |
| A | 0 | What time do the same token intervals take without region hooks? |
| B | 4 | With only both outer endpoints of $S$ and $P$, which takes longer? |
| C | 8 | Add matched endpoints for $W$ inside $S$ and $Q$ inside $P$. Does the outer gap change? |

One block of three adjacent requests per permutation, ABC, CBA, BCA, ACB, CAB and BAC, gives 18 timed requests. Six is the smallest number of blocks covering all six orders once. Each arm occurs twice in each slot and each ordered transition occurs twice within blocks. This design balances local order, with no protection against every source of drift. Exclude one warm-up and separate route diagnostics from timing. Compare diagnostic routes including ordered indices, validity, bias and pre-cast attention to stock, including both switches. Require every timed request to match the exact saved IDs, termination, page bytes, cache and path checks. A wrong, missing or failed row invalidates the decision. Retain all attempts.

For block $i$ let $T_{ia}$ be the sample total for arm $a$ and $g_{ia}=S_{ia}-P_{ia}$ for $a=B,C$. Define a descriptive hurdle in milliseconds

$$
D=\max_i\max\bigl(|T_{iB}-T_{iA}|,\ |T_{iC}-T_{iA}|,\ |T_{iC}-T_{iB}|,\ |g_{iC}-g_{iB}|\bigr).
$$

Report all paired differences, medians and the fractions of each sample spent in each region. Call selection separated only if **all** 12 outer gaps exceed $D$. Apply the same rule to $-g$ for preparation. For example, a smallest lead of 4 ms with a 5 ms shift withholds a ranking even with all positive gaps. A reversal under lighter marking also withholds it. The hurdle screens for fragility, with no confidence or causal interpretation. Report $W-Q$ under C separately. A claim for weighting would require all six differences to exceed the same hurdle and a later isolated test. Nested timestamps alone cannot price the second sort.

## Proposed order for the vote

1. First run the light, balanced timing comparison above on the same three-page sequence. Keep the calculations fixed. Continue using WP-0071 full refresh as the Linux research baseline.
2. If both $S-P$ and $W-Q$ separate in the proposed direction, isolate the already ordered path. Compare otherwise identical stock and one-sort-removed weighting over captured rows, including the cost of entry and guard logic. Require byte equality for the shifted rows, threshold, support, priors, ordered indices, validity, bias and pre-cast attention. Challenge both cutoffs, ties, masks, fallback, nonfinite replacement, signed zeros, changing pages and request resets. Compare device-complete sequence time in balanced pairs outside instrumentation. Any mismatch or inconsistent advantage stops that candidate. Only a subsequent complete-request comparison could establish a page benefit.
3. If preparation cleanly leads, inspect its three components before choosing a change. If only the outer selection span separates, examine the non-weighting portion too. If there is no separation or the inner hooks reverse it, report that uncertainty and stop the ranking. An inconclusive ranking cannot disprove a local improvement. Seek a direct isolated cost contrast before any broader change, without repeating the same profile indefinitely. Keep history storage for a demonstrated longer-prefix problem. Leave prefill, eligibility caching, maximum replacement, rank caching and fusion outside this test.

The next proposed experiment is step 1 only. This decision ranks research questions. No implementation, model execution, CUDA events or product release is authorized by this document.

## Reproduction and custody

[Assignment](../../coordination/WP-0075/assignment.md) · [Independent chair opening](../../coordination/WP-0075/chair-opening.md) · [Evidence and optional CPU command](../../coordination/WP-0075/offline.md) · [WP-0074 findings](../WP-0074/findings.md). Chair synthesis by eld-coordinator. The four source memos remain immutable. Readings use WP-0074 evidence `a092333063b0fa17f1c20f5612946ffcdabd52b0` and the earlier WP-0069 trace `9c81388b487016a45bddcc6d08a6322ff9db8073`. Run from the repository root with Python 3.12.

```sh
python3 -I -B docs/research/WP-0075/check.py
python3 -I -B docs/research/WP-0075/trace.py
```
