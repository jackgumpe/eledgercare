# Replaying the main attention projections did not establish a speedup

**Keep the existing Linux router replay and leave the main query, key and value projections eager.** On pages 25–27 the extra graph won four of eight comparisons. The median paired difference was **0.276 ms slower** over a request lasting about 9.2 seconds. The measured variation was much larger. We have evidence of a first-step penalty and no reliable direction for the rest of decode or for the whole request.

[All pairs, controls and slot clocks](measurements.md) · [Frozen protocol and derivation](README.md) · [Offline reconstruction](reproduction.md) · [Full precision record](../../coordination/WP-0093/summary.json)

![Paired request, first-step and later-step savings in milliseconds. Every first step was slower with main projection replay. The full clock and the remaining steps each split four wins each way.](pairs.svg)

## Which part changed?

The [earlier 11.01% reduction](../WP-0092/findings.md) came from replaying the router on a 48-page register. Both arms in this experiment already use that router, summary reuse and ordered Entmax. The new question concerns only the **additional** value of replaying the three main attention projections. We used a single loaded Linux worker on an RTX 5070 Ti and one synthetic three-page window with 210 decode steps. Each measured B created and retired its own set of twelve main graphs. A kept the three original module calls. Neither path captured position changes, cache writes or attention.

| Endpoint | Replay wins | Median paired saving | Balanced saving | Variation hurdle | Repeat floor | Direction |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Whole request | 4/8 | −0.276 ms | −7.938 ms | 171.933 ms | 111.992 ms | Unresolved |
| Decode through stop | 4/8 | −0.106 ms | −39.019 ms | 149.550 ms | 123.551 ms | Unresolved |
| First step including setup | 0/8 | **−7.039 ms** | −7.219 ms | 1.300 ms | 1.295 ms | **Slower** |
| Other 209 steps | 4/8 | +6.932 ms | −32.216 ms | 148.833 ms | 123.952 ms | Unresolved |
| Whole request with recorded setup and disposal removed | 4/8 | +6.690 ms | −0.865 ms | 172.217 ms | 111.992 ms | Unresolved |

Savings are A minus B. The last row is a sensitivity calculation. The first two rows determine the primary timing decision. The 32 measured calls also include eight separate A/A pairs. Neither those controls nor the main comparisons qualify in either direction on the complete clock. This does not establish equivalence or a general slowdown.

For example, in round one [A](evidence/time-2.json) took 9,231.698 ms and [B](evidence/time-3.json) took 9,163.703 ms, saving 67.995 ms. The next pair reversed order and lost 51.530 ms. Their average is +8.233 ms. The other three opposite-order averages were +100.319, −111.902 and −24.108 ms. The middle two average to −7.938 ms. The first two absolute control differences alone averaged (187.531 + 36.452)/2 ≈ 111.992 ms. The [decision](README.md) requires consistent direction, at least seven wins and clearance of both thresholds. Even a perfectly repeatable setup penalty can disappear within the variation of the full clock.

Across all eight comparisons A took 73.893 s and B took 73.948 s in total. B used 54.915 ms more. Using the immediately preceding A for every comparison gave B 90.083 ms more. The median first following A minus second following A was −8.503 ms. No observations were removed. Alternating orders cannot eliminate nonlinear drift.

## Why is the result inconclusive?

The first choice interval lost between 5.720 and 8.716 ms in every comparison. The recorded median capture time was 6.763 ms. Median disposal took another 0.286 ms after the stop choice. The median of their paired sums was 7.058 ms. This is consistent with first-use overhead. It does not establish that setup accounts for every difference.

The **remaining 209 steps** sometimes recovered the loss and sometimes widened it. Their paired savings ranged from −254.670 to +65.540 ms. The median of the eight differences was positive, while the balanced estimate was negative. Subtracting recorded acquisition and disposal from B cannot reproduce the scheduling or storage behavior of genuinely resident graphs.

The [post-run clock reconstruction](reproduction.md#locate-variation-after-seeing-the-result) separates four nonoverlapping intervals. Positive values favor replay.

| Interval | Sum of paired savings |
| --- | ---: |
| Render to first choice | +15.124 ms |
| First decode step | −56.646 ms |
| Other 209 steps | −283.881 ms |
| Stop to durable output and drain | +270.489 ms |
| **Whole request** | **−54.915 ms** |

Two observations explain why the near-zero total alone is misleading.

* **Largest apparent win, round three.** Of 212.490 ms saved, 164.548 ms came after the stop choice. The [eager tail](evidence/time-11.json) was 187.759 ms against [23.211 ms on replay](evidence/time-10.json). The clock includes completion, output handling, instrumentation and drain. It cannot attribute that difference to one operation.
* **Largest loss, round five.** Replay took 260.088 ms longer. Of that, 254.670 ms arose in the last 209 intervals. Replay won only 81 of those positions. Its largest single deficit was 17.303 ms, so a single stall cannot explain the loss. Compare [A at slot 20](evidence/trace-20.json) with [B at slot 21](evidence/trace-21.json).

These are descriptive observations on dependent positions. Neither identifies the host scheduler, device, storage or a particular kernel as the cause.

## What did replay actually replace?

The [router projection](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L365-L377) includes finite-value handling, normalization, rotation and type conversion as well as projections. The [main candidate](attention.py) replaced three linear module calls. Each use still makes one input copy, one graph launch and three output clones plus the Python guard checks. [Astra](../../agent-reports/eld-rd-carbon/WP-0093/001_2026-12-26_research_eld-rd-carbon.md) counted 25,804,800 logical payload bytes per B. [Opus](../../agent-reports/eld-owner-probe/WP-0093/002_2026-12-26_review_eld-owner-probe.md) pointed out that a hypothetical 5 µs of guard overhead per layer visit would consume 12.6 ms per request. We did not time those guards in isolation.

The [simple cost model](README.md) gives a useful distinction. Over 2,520 visits a constant 2.80 µs saving per visit would approximately pay back the observed 7.058 ms median setup and disposal. The **observed** repeat floor alone corresponds to 44.44 µs per visit if spread uniformly. These are scale comparisons under fixed costs. Neither is an estimate of the real per-visit saving or a forecast of the next run's noise.

## Correctness and memory

All 38 slots completed without retry. The warm-up matched its stock reference. The other 37 outputs matched the [original stock record](../WP-0086/evidence/output-9.json) byte for byte, including IDs, termination, parsed pages, links and witness. Every call started with a fresh history. The 36 main projection weights matched their checkpoint bytes before and after the series.

One excluded [eager diagnostic](evidence/trace-35.json) and two [successive](evidence/trace-36.json) [replays](evidence/trace-37.json) verified 7,560 raw page-coordinate and key/value append checks. All 5,040 replay triples matched eager bytes. Another 5,028 checks verified a previous triple after the next overwrite. The last triple per layer lacks a subsequent overwrite. The three passes matched all twelve per-layer digests covering projected outputs, positions, rotated queries and keys, unrotated values and final key/value histories. Intermediate byte comparisons were confined to diagnostics. Their readbacks change the timing environment.

| Exit boundary | Torch reservation | Change from 7,134 MiB warm level |
| --- | ---: | ---: |
| [Router acquired](evidence/memory-1.json) | 7,192 MiB | +58 MiB |
| [Eight measured main sets and router retired](evidence/memory-34.json) | 7,384 MiB | +250 MiB |
| [Both diagnostic sets resident](evidence/memory-36.json) | 7,432 MiB | +298 MiB |
| [Diagnostic reuse and retirement](evidence/memory-37.json) | 7,432 MiB | +298 MiB |

One side stream added 34 MiB. Two router sets accounted for 48 MiB in tagged pools. Nine main sets accounted for 216 MiB in tagged pools. Each set added 24 MiB, matching the revised two-router prediction. No reservation change occurred outside acquisition at the observed boundaries. Allocation retries were zero. The main set retained 60 tracked objects between diagnostic calls and zero at final exit, with no router objects remaining. At exit all 264 MiB in tagged pools were idle and reserved. One reuse observation cannot establish long-run stability. The maximum sampled process total was 7,790 MiB.

## Decision and next experiment

[Neon independently reconstructed the decision to withhold the change](../../agent-reports/eld-math-reviewer/WP-0093/003_2026-12-26_review_eld-math-reviewer.md) at `2649d87cd9eb91aff93a2ac82aba12bed3734e94`. The review reproduced the first treatment and control pairs and flagged two unusually long intervals after the stop choice. The raw clocks confirm 135.777 ms in slot 7 and 187.759 ms in slot 11. Capture falls inside the first step. Disposal falls after the last choice.

Neon recommends testing CPU affinity before widening capture. In the [earlier retrospective comparison](../WP-0088/findings.md#what-happened-when-the-cpu-mask-changed), pinning to CPU 1 eliminated measured migrations, while run-queue time rose from 33.2 to 218.9 ms over eight calls. Median absolute deviation in elapsed time rose from 51.6 to 109.3 ms. We cannot count on pinning to reduce variation. Before a further whole-document capture trial, compare unrestricted scheduling with a single-CPU restriction rotated across all six physical cores. Record where the issuing thread actually ran, how long it waited in the queue and how request time varied.

**Keep router-only replay as the research comparator.** A potentially small projection gain could be hidden by request variation. It is also possible that copying, checking and publishing cost as much as three eager calls. The full-request clocks cannot distinguish those explanations.

I recommend a short, isolated comparison first. Follow the [earlier paired projection method](../WP-0089/findings.md#what-changed-on-the-critical-path) and its [timing and ownership assumptions](../WP-0089/README.md) at `7bc69210b18d3ae37ef0f3d1391c6787e52b88fb` with the same ordered hidden states held privately on the device. Compare three native projections with one resident graph using all current copies, guards and clones. Check bytes before timing. Measure host issue and synchronized completion separately over the same 2,520 visits, with opposite orders and matched repeats. Keep first acquisition and disposal separately chargeable. If the difference in host issue time disappears when we wait for the GPU to finish, we have no evidence that the projections finish sooner. Apply the same eight-pair rule with each synchronized sweep as one observation. If synchronized time saves d ms per sweep before paying a one-time setup and disposal cost C ms, n identical sweeps save nd − C ms by addition. For example, d = 2 and C = 7 require four sweeps to come out ahead. With d ≤ 0 there is no break-even point for positive C. Both quantities require measurement. Require exact bytes, complete attempts and a positive local result above repeat variation before spending another long document run on this boundary. If that test fails, park the three-projection graph. The [comparison across CPU cores](../WP-0088/findings.md#decision-and-next-experiment) comes next either way. Adaptive scheduling remains third.

[Source](README.md) `401e2f167aee9ecf529f8e5fbb4a9d5674220e93` · [Sole release](../../coordination/WP-0093/release.json) `ef86eceea3d3f13618b9ea0f03068e13a50837db` · [276 sealed records](../../coordination/WP-0093/checks.json) `6509e3c71f08fd8db339d6a150794281281a60e6`. The [supervisor](evidence/terminal.json) ran for 384.795 s. [GPU returned](evidence/return.json). No new live work, production, topology or deployment change was released.
