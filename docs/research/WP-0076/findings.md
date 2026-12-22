# Neither router stage has a dependable timing lead

**Keep the full-refresh summary cache. The next useful question is what the second sort in Entmax actually costs.** Query/key preparation took longer than selection in 11 of the 12 instrumented requests. Its lead was small relative to the variation between readings. The original hypothesis of a clear selection bottleneck did not survive a comparison with full preparation. We have no evidence here of a page speedup from editing either stage.

[Design and prediction](../../agent-reports/eld-rd-carbon/WP-0076/001_2026-12-22_research_eld-rd-carbon.md) · [Protocol](README.md) · [All results](../../coordination/WP-0076/summary.json) · [Original records](evidence/)

## One workload, three ways of measuring it

After warm-up and a separate stock versus cache comparison, one resident native Linux worker read the same three-page synthetic input 18 times. All 18 used WP-0071 full refresh. Each block of three requests used each clock setting once. Each row below summarizes six requests. The sample covers 16 matching cache hits per request, including both changes of page and all 12 layers. The denominator for the shares is the sum of those 16 intervals between token choices. Each displayed median is calculated separately.

| Setting | Whole request median, s | Sample median, ms | Preparation share | Selection share | Median selection minus preparation, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · choice clocks | 10.342 | 741.878 | — | — | — |
| B · add outer clocks | 10.353 | 743.402 | 17.76% | 17.31% | −3.254 |
| C · add paired inner clocks | 10.448 | 753.077 | 17.87% | 17.56% | −2.344 |

The two full spans are preparation $P$ from indexer position setup to just before the key append, and selection $S$ from page eligibility to attention entry. Scoring falls between the two spans. C also brackets projection and normalization $Q$ inside preparation and Entmax weighting $W$ inside selection. This compares host time including dispatch, Python work and waits. It cannot isolate the duration of kernels on the GPU.

## Why 11 out of 12 was insufficient

Each gap $g=S-P$ below is calculated within one request before summarizing. Negative gaps mean preparation took longer. Units are milliseconds per sample of 192 layer visits. The last column subtracts the two inner spans from the respective outer spans in C. For each C reading, its last two columns sum to its outer gap before rounding.

| Block | Order | B gap | C gap | Change C−B | C inner $W-Q$ | C remainder |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | ABC | −3.570 | −0.661 | +2.909 | +2.004 | −2.665 |
| 2 | CBA | −2.199 | −2.109 | +0.091 | +0.943 | −3.052 |
| 3 | BCA | −1.185 | −2.579 | −1.394 | +0.736 | −3.315 |
| 4 | ACB | −4.230 | +0.654 | +4.884 | +3.357 | −2.703 |
| 5 | CAB | −5.215 | −4.487 | +0.728 | −0.167 | −4.320 |
| 6 | BAC | −2.938 | −5.423 | −2.485 | −1.126 | −4.296 |

**Outer clocks alone.** Preparation took longer in all six B readings. The smallest lead of 1.185 ms in block 3 fell below the B range of 4.030 ms between blocks 3 and 5. This already fails the lighter screen.

**Adding the inner clocks.** The gap reversed direction in block 4. There the [outer reading](evidence/trace-14.json) gave preparation a 4.230 ms lead, while the [nested reading](evidence/trace-13.json) gave selection a 0.654 ms lead. This was the largest absolute paired change, 4.884 ms. The C range from blocks 4 and 6 was 6.077 ms. The [frozen decision](report.py) requires the minimum lead in one direction over all 12 readings to exceed the largest of the two ranges and the paired change. Neither direction passed. The result matches Astra's prediction. No population probability or equality of underlying costs follows.

**Inside C.** Weighting took longer than projection and normalization in four of six readings. The median difference was +0.840 ms. The rest of preparation took longer than the rest of selection in all six, with a median gap of −3.183 ms. Comparing the whole selector against only projection would omit that extra preparation work. These differences are descriptive. No clock brackets the sort itself.

## How sensitive was the measurement?

The following differences use the same sampled positions across settings in each block. Units are milliseconds. These differences include ordinary drift and work outside the two spans, as well as instrumentation. Positive values mean the first setting took longer.

| Block | B−A | C−A | C−B |
| ---: | ---: | ---: | ---: |
| 1 | −17.233 | +4.368 | +21.600 |
| 2 | +35.863 | +18.480 | −17.383 |
| 3 | +10.382 | −6.624 | −17.006 |
| 4 | −0.294 | +41.454 | +41.748 |
| 5 | +0.697 | +26.403 | +25.707 |
| 6 | +4.434 | +2.618 | −1.816 |
| Median | +2.565 | +11.424 | +9.892 |

The original [WP-0075 sensitivity screen](../WP-0075/proposal.md#smallest-comparison-that-would-change-the-decision) also withheld a ranking. The largest within-block sample difference was C−B in block 4, 41.748 ms. Even a stable directional gap could contain a consistent marker bias. Repeating a result under two sets of hooks cannot eliminate that possibility.

B recorded 768 tagged and 912 untagged region callbacks per request. C recorded 1,536 and 1,296. Each monitored code object underwent 16 activation and deactivation cycles. The 96 local event changes in B and 160 in C took place at choice boundaries. No region callbacks fired on unsampled steps. Median time directly inside activation calls and their enclosing loop was 0.295 ms per B sample and 0.424 ms per C sample. Disarming occurs after the closing choice timestamp. Whole-request time includes setup, changes and cleanup. The untagged counts are request totals. We cannot apportion those callbacks by step or subtract a per-callback cost.

## What was checked

All 21 slots passed with zero retries or exclusions beyond the planned warm-up and diagnostics. The [stock](evidence/trace-1.json) and [reuse](evidence/trace-2.json) diagnostics matched at 2,520 paired layer visits across 210 emitted tokens, including the switches at 71 and 209. Each cached layer built the table eight times and reused it 202 times. All 20 three-page requests reproduced the [archived reference](../WP-0074/evidence/output-5.json) byte for byte with exact tokens, raw text, page layout, stop and monitored path. Internal tensors were compared only in the diagnostic pair. Stock equivalence preserves the blank page and inherited reading errors.

The [release](../../coordination/WP-0076/release.json) pinned source `b6e361d9f6f512924fe8073b77d20ec3b943fd29`, [source review](../../agent-reports/eld-owner-probe/WP-0076/002_2026-12-22_review_eld-owner-probe.md) and device. Peak Torch reserved memory was 7,134 MiB. The [return](evidence/return.json) confirmed service and worker exit, zero compute jobs and lock return. Installation, input rasters and model bytes matched before and after. The [inventory](../../coordination/WP-0076/checks.json) covers 133 files at `2d175a2c724aac0ad4ad08383ca0cf1ce798379d`. Use the [two offline commands](README.md#reproduce-offline) to verify the saved summary.

## Independent review and next question

[Neon /003](../../agent-reports/eld-math-reviewer/WP-0076/003_2026-12-22_review_eld-math-reviewer.md) reproduced the checks and accepted the unresolved verdict. The reviewer suggested examining the second sort or the cost of preparation outside projection. The reviewer read the untagged callback totals as evidence that disabled lines were reactivated at each sampled step. The counts are consistent with that reading, but the retained totals do not establish the distribution within each request. This does not affect the verified timestamp order or the decision.

**Stop ranking these spans on this input.** I would next test just the second sort because [the input is already ordered](../WP-0075/proposal.md#a-narrow-identity-and-a-tempting-wrong-shortcut) and we can hold the rest of the computation fixed. The larger preparation remainder is a group of operations whose removable portion remains unknown.

A later experiment should check the GPU result for ties, both signs of zero, finite sentinel slots, nonfinite replacement, the 16-to-12 cutoff and page changes. Preserve the first selection, maximum, full weighting window, rank vector, support calculation, validity and final biases. Require exact downstream tensors and output. After parity, time the single change against otherwise identical full refresh in balanced pairs without region hooks. A local saving would still need to survive a complete-request comparison. No such change or additional run is included here.
