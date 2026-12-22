# Does the full refresh still help when the document changes?

[WP-0071](../WP-0071/findings.md) saved a median paired 7.49% on one repeated page. [WP-0073](../WP-0073/findings.md) showed why reducing work inside the remaining calls gave little benefit. This study asks whether the simpler cache still preserves decisions and improves time when page contents and eligibility change. A separate question is which parts of decoding consume time on cache hits.

## What may be reused

Carry forward the summary equations, masking proof and request lifetime in [WP-0071](../WP-0071/README.md) at `0bfa4a020a512161616eb85f0bcbe8713c7e8f9e`. The [actual builder](../WP-0070/bench.py#L34-L70) is unchanged. At one layer let $p$ be the zero-based position of the key just appended, $b=\lfloor p/32\rfloor$ and $c$ a block index. The current table has $b+1$ columns. Each key $k_i$, learned per-layer vector $h$ and current query $q_p$ has 128 components. For the real rows in block $c$, logits are $a_i=\operatorname{clip}(k_i^\top h/\sqrt{128},-10^4,10^4)$. For finite inputs the weighted summary and unmasked score are

$$
m_c=\frac{\sum_i \exp(a_i-\max_j a_j)k_i}{\sum_i \exp(a_i-\max_j a_j)},\qquad
s_{pc}=\operatorname{clip}(q_p^\top m_c/\sqrt{128},-10^4,10^4).
$$

The maximum is over real rows of the same block. One exponential is one, so the denominator floor cannot bind. Preserve native padding, order, guard values and FP32 operations. A invokes stock on every step. B uses the same calculation at the first decode step and every subsequent multiple of 32. Both score every step and mask $c>b-4$ before selection. Appending within $b$ can only alter $m_b$, which is masked. Every earlier column remains identical if the history is append-only and the summary vector fixed. At a crossing B rebuilds all columns. This proves the masked-score invariant under those assumptions. It fails if keys are edited or the active column becomes eligible. Live byte checks address floating point and implementation risks on the tested inputs.

The real prompt length is $P=5+274L$ for $L$ input pages, with 273 image tokens and a marker per page. The witness must match the exact prompt. For $N>0$ generated IDs before stop, each layer makes $1+\lfloor(P+N-1)/32\rfloor-\lfloor P/32\rfloor$ builds because these are the first position plus the crossings in $(P,P+N-1]$. One position is forwarded for every emitted ID including the last one which leads to stop. For example a three-page prompt starts at 827 and next refreshes at 832. Requests start with empty tables and end by releasing them. A page change **inside** a request updates eligibility independently of the refresh schedule.

## Test the mask at real page changes

The independent [candidate reconstruction](inputs.py) numbers pages from zero. At step $t$, count generated page markers through ID $t$ and subtract one to obtain the query page. For each block containing image rows, allow the page if it lies between the smallest and largest page numbers of those rows. If none match, open the page mask, then apply the original distance and fallback rules. For example block 8 spans positions 256 through 287 of the multipage prompt and includes images from pages 0 and 1. At the first page switch it stays allowed. Block 0 drops out and block 9 joins. Merely checking a marker count would miss a stale mask. Compare the actual masks on **both** diagnostic requests and compare the resulting ordered indices, bias and validity directly. Preserve the separate WP-0071 constructed top-16 tie and fallback test. A constructed competition does not imply 17 eligible image blocks on a real page.

[Inputs](../../coordination/WP-0074/rasters.json) are short prose, a different ruled materials order and the first three pages of a four-page inspection fixture in one native three-page call. Page 3 has no printed content. Page 4 is outside the three-page window. Use pinned 300 dpi RGB hashes, page numbers and raw source digests. The comparison tests fidelity to stock. It does not measure correctness against printed truth.

## Frozen decision

[Schedule](series.py) starts with one excluded A.pdf warm-up. G is a stock diagnostic and H is a cache diagnostic per case, before any timed pair. Require direct parity on all 12 layers at every position for queries, key history, completed summaries, presence, masked scores, page candidates, selected routes and pre-cast attention. Compare the first key prefix and appended keys, checking each extension against the previous prefix. Receipt digests survive, private tensors do not. Require the same triton prefill, exact token IDs, guard counts, stop, raw bytes, ordered parsed pages and witness as that case's stock record on every repeat. Any mismatch, failed or missing request withholds the conclusion. No filtering of slow rows.

Within each case the order is D, BA, AB, AB, BA, BA, AB, D. D is a separate profiled B. A and B are measured with token choice clocks only, in one resident worker. Include rendering, request setup, native inference, cache teardown and durable raw and parsed output. Exclude load, prior diagnostic comparisons, final evidence checks and separate timing records. The second clock runs from first choice through stop.

For each adjacent pair take stock minus reuse in nanoseconds and divide by stock time to obtain the fraction saved. Report the median of each quantity per workload and separate the orders. Require all six reductions strictly positive on both clocks and median elapsed saving greater than the observed range of the six stock times. For example six 0.4 s wins over a 0.5 s stock range would still fail. Under independent draws from one continuous distribution with common median, the minimum of six differences is a one-sided lower bound on that median with coverage $1-2^{-6}$, since all six exceed the median with probability $2^{-6}$. Ordering, repeated data and shared device state can violate independence. Treat minima as descriptive, with no population or simultaneous confidence claim. A reversal limits the recommendation to passing inputs. Do not pool the three cases or promote anything to production.

## Which work remains between updates?

Profile the same 16 evenly spaced cache hits in each D run, or all unique such steps if fewer. Exclude the first decode and crossings. With $H$ hits, choose zero-based ranks $\lfloor j(H-1)/15\rfloor$ for $j=0,\ldots,15$. [Clock](comparison.py) anchors use the same pinned code objects and boundaries as WP-0069 and WP-0070. Each interval extends to the next event. Check every expected site in order and require the parts to sum to the sampled choice intervals. Include all 12 layers and the six selected expert calls at each of 11 mixture layers. Timestamps measure host elapsed time, including dispatch, monitoring and waits. No new per-site synchronization.

* Projection and normalization includes input cleanup through query and key normalization. Rotary work is separate.
* Selection includes page eligibility and scaling, top-k, entmax weighting, bias and validity up to attention entry.
* History includes main key/value update through indexer entry and router key concatenation through scoring entry. These are upper-level regions with surrounding bookkeeping.
* Expert dispatch includes sorting, host count read, issuing work and combining results. Keep selected expert execution, gating and the shared branch separate.

For a region divide its summed time by all sampled elapsed time in that reading. For each case compare each D total with the median total of the same positions across its six light B calls. Call a leader among these four regions separated only if it leads in both profiles and the smaller lead exceeds the larger absolute sampling shift. If either test fails, withhold that ranking. A common leader across cases would justify targeting that region next. Otherwise report workload differences and seek a narrower discrimination before any change. These observations are neither whole-page fractions nor recoverable savings.

## Reproduce

Run `python3 -I -B docs/research/WP-0074/check.py` offline. After publication run `python3 -I -B docs/research/WP-0074/report.py` to check evidence digests and reconstruct every contrast and profile. The chair also uses the WP-0066 environment with hidden GPUs for `inputs.py` and `check.py --torch-cpu`. See [assignment](../../coordination/WP-0074/assignment.md) and [plan](../../coordination/WP-0074/plan.md) for release ownership and resources.
