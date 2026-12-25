# Does replay still pay for itself after 2,878 decode steps?

**Yes on this dense three-page request.** Capturing the router graphs from live inputs saved a median **16.447 seconds per request (11.58%)**, including setup and disposal. Replay won all eight pairs, both overall and in the final 512 steps. The data cannot distinguish a growing saving from a shrinking or constant one.

[WP-0089](../WP-0089/findings.md) measured 11.16% on a 210-step request with ready graphs. Here the same model stayed loaded on one Linux RTX 5070 Ti. We repeated synthetic register pages 4–6 and started every timed replay with **no graphs or saved inputs**. The baseline was the retained Linux path with summary reuse and ordered Entmax. These two experiments are separate estimates against the same method. Neither percentage can be added to an earlier improvement against stock.

![Replay saved at least 11.58 seconds in every pair. Savings per step were positive in every early and late window. Eager repeats varied in both directions.](pairs.svg)

[All measurements](measurements.md) · [Frozen design and derivation](README.md) · [Primary results](../../coordination/WP-0090/summary.json) · [Two offline calculations](reproduction.md)

## What did the first use cost?

The only substitution was how the host submits the [router query and key projections](replay.py). For each of 12 layers the first live visit supplied three inputs, warmed the function and captured the same operations on a side stream. The worker replayed every visit, including the first, with fresh inputs and cloned outputs. This produced 34,536 query and key pairs per replay request. The growing key history, selection, attention, experts, stopping and prefill stayed outside capture.

The twelve setups took a median 31.165 ms per request. Disposal took 0.806 ms. The median of their **per-request sums** was 32.189 ms. These intervals already sit inside the synchronized clock from rendering through durable output. No setup charge was estimated or added later. The timing excludes process startup, model loading, the three diagnostics and subsequent auditing of published outputs.

| Clock | Eager median | Replay median | Median paired saving | Median paired reduction | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whole request | 141.945 s | 125.167 s | 16.447 s | 11.58% | 8/8 |
| Decode through natural stop | 140.906 s | 124.137 s | 16.273 s | 11.55% | 8/8 |
| Early 512 steps | 25.057 s | 22.068 s | 2.764 s | 11.00% | 8/8 |
| Middle 512 steps, descriptive | 25.284 s | 22.124 s | 2.916 s | 11.45% | 8/8 |
| Final 512 steps | 24.834 s | 21.941 s | 2.928 s | 11.94% | 8/8 |

We computed each difference and percentage inside the pair before taking medians. For example, [slot 6](evidence/time-6.json) took 142.656 s and [slot 7](evidence/time-7.json) took 126.386 s. The difference was 16.270 s, or 11.41% of that eager request. The eight whole-request savings ranged from 11.581 to 19.646 s. Together they saved **1,128.401403 − 997.981644 = 130.419759 s**. Decode accounted for 130.256702 s of that total. Issuing-thread CPU time fell by a paired median 16.300 s. This is consistent with reduced host submission work. The timings cannot separate dispatch, synchronization and device execution costs.

**Exploratory check of payback.** The first decode interval cost a paired median 28.292 ms extra. From the first choice, sum eager minus replay time for the first k complete intervals. The first k after which this sum stayed positive through stop was 7, 5, 7, 11, 11, 14, 14 and 12 in pair order. Pair 5 first went positive at 8 and lost its lead before 11. By step 14 all eight were ahead for good. This describes the recorded decode prefixes only. A shorter request with its own prefill, stop and disposal could behave differently.

## Did the benefit last?

[Astra's design](../../agent-reports/eld-rd-carbon/WP-0090/001_2026-12-25_research_eld-rd-carbon.md) separates two questions. Does a saving persist late? Does its magnitude change? The early interval [30,542) skips capture. It and the final interval [2366,2878) each include 16 summary rebuilds at identical relative offsets. The middle interval [1054,1566) provides context. Content, guard history and context length still differ.

Median savings per step were **5.40 ms early, 5.70 ms in the middle and 5.72 ms late**. All eight pairs favored replay in every window. As an exploratory cross-check, divide the savings on each page by its interval count (959, 960 and 959). The paired medians were 5.33, 5.67 and 5.82 ms per step. Only the capture interval lacked a positive median among the 2,878 offsets. These positions share the same requests.

We also ran eight pairs of identical eager requests, alternating which comparison ran first. To account for order, each adjacent pair of opposite-order differences is averaged. The four whole-request averages were 16.739, 18.136, 17.079 and 13.257 s. Their median of 16.909 s exceeded both the dispersion and order threshold of 2.782 s and the repeat threshold of 1.432 s. The largest absolute eager repeat gap was 2.785 s. The [frozen rule](README.md#can-the-advantage-persist-and-still-shrink) also checks signs by order and vetoes a directional repeat result. No repeat veto fired.

| Comparison | Median after balancing order | Dispersion and order threshold | Repeat threshold | Decision |
| --- | ---: | ---: | ---: | --- |
| Whole request | 16.909 s | 2.782 s | 1.432 s | Faster |
| Decode | 16.899 s | 2.966 s | 1.520 s | Faster |
| Early | 2.685 s | 0.760 s | 0.781 s | Faster |
| Late | 3.206 s | 0.744 s | 0.332 s | Faster |
| Early saving minus late saving | −0.462 s | 0.659 s | 0.858 s | Unresolved |

Six pairs saved more late, two less. The magnitude of the signed change cleared neither threshold. This leaves **the direction of change unresolved**, even though the late advantage itself is clear. The thresholds are decision rules for these eight pairs. They give no population confidence interval.

## Could a graph have kept stale data?

All 36 slots passed on their first attempt. One stock warm-up passed its own control. Each of the three diagnostics and 32 timed calls matched its complete [short](../WP-0086/evidence/output-9.json) or [dense](../WP-0086/evidence/output-2.json) stock record byte for byte, including emitted IDs, stop, text, parsing and witness. At one key per step, 827 prompt rows and 2,878 additions imply 3,705 rows per dense layer.

Across the [short](evidence/trace-1.json), [dense](evidence/trace-2.json), [short](evidence/trace-3.json) diagnostics a single set of graphs returned 39,576 query and key pairs. Every pair matched fresh eager bytes. Another 39,564 checks verified that the returned tensors survived the next overwrite, including both changes of input. The two short digests matched at all layers. The last result per layer had no later overwrite.

[Opus](../../agent-reports/eld-owner-probe/WP-0090/002_2026-12-25_review_eld-owner-probe.md) highlighted a limit on the inference. The diagnostic graphs were captured on the short request. Each timed replay captured its own graphs on dense inputs and passed visit, binding, history, output and restoration checks. We did not copy every intermediate result back for comparison in the timed calls. The live comparisons left digests and receipts for offline checks.

## What needs isolating next?

The [worker](../../../workers/local_ocr/local_ocr/worker.py#L164-L177) resets peak counters before each inference. Peak tensor allocation was 6,971.82 MiB on **all 32 timed calls**. Peak memory reserved by the allocator started at 7,192 MiB and rose by **58 MiB per new set of twelve graphs**, ending at 7,656 MiB. Eager calls showed the latest level even after graph disposal. These are [different PyTorch counters](https://docs.pytorch.org/docs/stable/notes/cuda.html#memory-management). Neither counter identifies the owner of an individual allocation. Eight captures establish neither a leak nor a plateau.

Among eager requests with a timed predecessor, median elapsed time was 141.550 s after replay (six) and 142.656 s after eager (seventeen). The order was constrained, and both groups varied over time. These figures cannot exclude carryover.

[Neon independently accepted both recovery and persistence](../../agent-reports/eld-math-reviewer/WP-0090/003_2026-12-25_review_eld-math-reviewer.md) at `90329a217f1b012e4758c64212733875bac81519`, with the change unresolved. The reviewer rebuilt all elapsed pairs from raw timings, inspected one full pair of traces and checked the window decisions against the summary. Neon also found that the first eager request after replay beat the next eager request in five of six transitions. The last six slots were faster in both modes. Neither observation isolates a causal effect of the preceding request.

Neon proposed retaining the same graph set or sharing a graph memory pool across inputs. The reservation trend makes this worth testing. For scale only, starting from the last observed 7,656 MiB, another 80 increases of 58 MiB would pass the 12,288 MiB research cap. We saw eight timed increases. Extrapolating a fixed increase gives no reliable request limit.

**Recommendation.** Keep router replay for Linux research. Before expanding capture to the main attention projections, isolate the growth in reserved memory. Use the short case in separate fresh workers. Compare repeated graph creation on a new side stream per request with the same captures on one reused side stream. Keep the projection and disposal policy fixed. Record the stream identity, reserved and allocated bytes after synchronized disposal, per-call peaks, timings and exact outputs. Similar per-request growth in both arms would weaken the explanation that switching streams alone causes the increase. If both keep growing, compare retaining one graph set across mixed inputs. Include a dense-first byte check. No host tuning, product change or further run is released here.

## Reproduction and custody

Run from the repository root with CPython 3.12. Both commands are offline.

```bash
python3 -I -B docs/research/WP-0090/check.py
python3 -I -B docs/research/WP-0090/report.py --brief
```

[Reviewed source](README.md) `5178460e1d31d7d6cd37cad9522678163b933ada` · [Release](../../coordination/WP-0090/release.json) `2762fcd8896cf315ae0dba126a7e777c86bcb547` · [224 sealed records](../../coordination/WP-0090/checks.json) `16ebfc07b6fc9f1639f0e81a3bf83e3e367d3c23`. The supervisor measured 4,613.489 seconds from opening to termination on its monotonic clock. The [device was returned](evidence/return.json) with no remaining compute process. No calls were missing or retried. The full 48-page replay, other document families, other hardware and cold model startup remain untested.
