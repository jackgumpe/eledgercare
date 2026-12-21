# Reusing completed block summaries shortened the one-layer Linux replay

**Can a router skip work and deliver the same attention result sooner?** On a fixed prefix, reusing completed block summaries did so in all eight paired comparisons against both controls. The median paired reduction was **111.878 ms (20.48%)** against fresh computation and **121.528 ms (22.33%)** against the original functions. These times cover one layer's scoring, selection and attention across 363 recorded steps. All ten pages in the study ran the stock model. The effect on a whole page is unknown.

[Decision and mathematics](README.md) · [Raw timing and verification records](evidence/) · [Replay output](../../coordination/WP-0070/summary.json) · [Recorded file digests](../../coordination/WP-0070/checks.json)

## What changed when we reused work?

The [team's second priority](../WP-0068/README.md) distinguished two possible savings. One avoids recreating simple ranges of block and rank indices. The other avoids reducing all earlier keys again while the current query remains in the same 32-token block. Only the second met the [predeclared rule](README.md#compare-the-two-single-changes) of eight wins out of eight against **each** control.

| One sequence at layer 5 | Median time in ms | Wins vs fresh | Median paired reduction vs fresh | Wins vs native | Median paired reduction vs native |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original native functions | 546.979 | | | | |
| Research implementation, fresh each step | 542.274 | | | 5/8 | 1.94% |
| Reuse only block and rank vectors | 518.826 | 7/8 | 3.21% | 8/8 | 4.54% |
| Reuse only summary tables | **429.277** | **8/8** | **20.48%** | **8/8** | **22.33%** |

For block i with comparator time Cᵢ and treatment time Tᵢ, use Dᵢ = Cᵢ − Tᵢ. Take medians of Dᵢ and Dᵢ/Cᵢ separately across eight blocks. For example the first summary comparison against fresh is 567.860 − 442.140 = 125.720 ms. Subtracting the two overall medians would give a different estimate. The fresh implementation controls for Python, decorator and entmax implementation differences from stock. Each replay includes initialization from empty state, output retention and a final device drain. Verification happens outside the interval. The first validation pass per arm is excluded.

| Block | Fresh minus summaries, ms | Native minus summaries, ms | Fresh minus vectors, ms | Native minus vectors, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 125.720 | 129.983 | 25.955 | 30.217 |
| 2 | 112.153 | 96.207 | 30.419 | 14.472 |
| 3 | 103.014 | 120.807 | 16.812 | 34.604 |
| 4 | 113.569 | 137.979 | **−7.680** | 16.731 |
| 5 | 101.023 | 118.088 | 8.671 | 25.737 |
| 6 | 103.023 | 133.260 | 14.258 | 44.495 |
| 7 | 111.602 | 102.536 | 32.257 | 23.191 |
| 8 | 134.664 | 122.250 | 17.930 | 5.516 |

**Why the distinction matters.** The vectors variant reduced 726 range constructions to 21 but took longer than fresh in block 4. A comparison only to the original functions would have advanced it. The summary variant kept all 726 range constructions and did 13 full table builds with 350 hits in each sequence. Its smallest paired advantage was 101.023 ms against fresh and 96.207 ms against native. No combined treatment was tested.

## What equality means here

The captured request used inclusive positions 279 through 641. The query block changed from 8 through 20. At p = 479, block 10 is the newest possible remote block. At 480 the table is rebuilt and block 11 first becomes distance-eligible. At 481 only the current masked block can have changed. The [invariant](README.md#reuse-spans-only-one-live-prefix) relies on immutable earlier keys, fixed weights, matching shapes and consecutive positions. We checked the actual prefix and recomputed every query product, mask, selection and native attention. The replay takes page allowances and projected inputs from the original computation. It does not test generating those inputs in a modified worker.

All nine dense outputs matched the saved [Linux page](../WP-0067/evidence/output-1.json) byte for byte, including 363 token IDs, layout, stop and observer evidence. The warm-up matched its own reference. The 36 replay sequences produced 13,068 position checks, including four unscored sequences, with zero mismatches or omitted positions. Per position the worker checked exact shape, dtype, device and bytes of masked scores, ordered indices, bias, validity and FP32 attention output. It also checked previous completed summaries and presence bits on the three research paths. Thirty synthetic selector comparisons covered ties, fallback, changing eligibility and empty remote sets.

The receipts record these checks and the reference digest. Offline readers can verify receipt consistency and independently recompute the timings. The private tensors were never serialized, so a fresh numerical reproduction needs another authorized capture. Preserving output also preserved the [known seal ID error](../../coordination/WP-0068/checks.md). There is no accuracy claim.

## What the host timings isolate

[Priority 1](../WP-0069/findings.md) left preparation and selection close together. Four adjacent pairs compared coarse A events and detailed B events in both orders on the same eight positions, 477 through 484. Each region below covers 96 visits across 12 layers per dense read. Medians are across the four B reads. These are elapsed host intervals containing Python work, monitoring, waiting and device submission. They cannot isolate a single kernel.

| Parent | Median times of components in ms | Median lead over runner-up | Largest absolute paired parent change | Result |
| --- | --- | ---: | ---: | --- |
| Preparation | Setup 16.534 · sanitization, query/key projection and normalization 35.571 · rotation and cleanup 16.942 | 18.629 ms | 11.776 ms | Projection group clears the screen |
| Selection | Eligibility and scaling 11.540 · top-k 2.499 · entmax weighting 36.117 · gather, bias and validity 17.220 | 18.897 ms | 21.599 ms | Weighting led four times, separation unresolved |

The leading component must win every B read with a median lead larger than the worst paired parent change. The lead is computed within each read. Hook overhead and ordinary drift both contribute to the parent change. Keep the second pair in view.

| Slots in time order | Preparation B−A, ms | Selection B−A, ms | Eight-step window B−A, ms | Entire page B−A, ms |
| --- | ---: | ---: | ---: | ---: |
| 1 A, 2 B | −0.158 | 1.028 | −1.353 | −100.540 |
| 3 B, 4 A | 11.776 | 21.599 | 112.554 | 212.459 |
| 5 B, 6 A | 2.737 | 1.299 | 7.650 | 343.543 |
| 7 A, 8 B | 5.751 | 7.898 | 34.666 | 262.872 |

In [slot 3](evidence/trace-3.json) every measured step took 59.77–64.28 ms. [Slot 4](evidence/trace-4.json) ranged from 47.97 to 52.12 ms. The difference spans the window. Removing this pair would change the selection decision. There is no independent failure justifying its exclusion. The median full stock page times were 18.319 s for A and 18.483 s for B. These compare instrumentation, with no treatment active. A projection group's size alone does not establish how much work can safely be removed.

## Decision and next experiment

[Opus](../../agent-reports/eld-owner-probe/WP-0070/001_2026-12-21_review_eld-owner-probe.md) checked source, event placement and exactness before release. The [independent outcome review](../../agent-reports/eld-math-reviewer/WP-0070/002_2026-12-21_review_eld-math-reviewer.md) reproduced the paired results, including the negative vector comparison and unresolved weighting lead. It identified a boundary worth testing explicitly. The live synthetic tie cases used width 9. The real prefix reached width 21 but did not force ties at the 16-candidate cutoff. Include ties across that cutoff in the next parity check. The current length-only range lookup relies on one validated request, layer, device and dtype. Peak memory is cumulative within capture and replay. The evidence supports proceeding to a new study with these restrictions.

**Recommend a single integrated comparison of summary reuse against stock on native Linux.** Start with a separate parity check across all 12 layers, including block boundaries, a request reset and unchanged live page eligibility. If exact, time balanced page pairs with normal monitoring, fresh request state, all cache construction and reset costs, device completion and durable output. Use identical synthetic pages and compare paired elapsed page time, time after first choice and peak memory. Require exact token and page parity. Count all attempts, stop on disagreement and withhold a gain if the change fails to outrun matched stock variation. Keep fixed vectors, expert dispatch, preallocation and projection changes out of that comparison.

One synthetic prefix, one layer, one resident process and repeated measurements cannot establish performance on a new page. Retaining all prefixes increased observed peak Torch reservation from 7,134 MiB on timed reads to 7,908 MiB on capture. That is a cost of this experiment. A live implementation has a different memory lifetime. Multiplying the isolated difference by twelve or applying the percentage to a whole page is unsupported.

## Reproduce the decision

Run the following from the repository root on CPython 3.12. Neither command opens the device.

```sh
python3 -I -B docs/research/WP-0070/check.py
python3 -I -B docs/research/WP-0070/report.py
```

The [source](bench.py) was frozen at `0371ee8e306f1ef8dd675a21d7858475fa8c459e`. [Single-use release](../../coordination/WP-0070/release.json) `a801cdca26cb34cccc9e76c838b1b6b2e6b9f748` ended with [verified return](evidence/return.json). The evidence revision is `b0e7cd46166062ad6e9532697d4bdbe8ce1d3458`. No modified page run, installation or product change is released.
