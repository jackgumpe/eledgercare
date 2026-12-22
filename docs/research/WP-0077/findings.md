# Removing the second sort saved about a tenth of a second on three pages

**Keep the ordered-input change as a Linux research candidate.** On the same synthetic three-page request, skipping the second sort in Entmax won all eight complete-request pairs. The median paired saving was **106.152 ms (1.075%)**. All 18 three-page outputs, including the diagnostic pair, matched the archived stock bytes. The [pre-run prediction](../../agent-reports/eld-rd-carbon/WP-0077/001_2026-12-22_research_eld-rd-carbon.md) anticipated an isolated saving and an unresolved request result. Both timing screens passed.

| What was timed | B wins | Median of paired savings | Median of paired percentages | Median block saving | Required to exceed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2,520 weighting calls | 12/12 | 115.636 ms | 14.383% | 114.818 ms | 18.819 ms |
| One three-page request | 8/8 | 106.152 ms | 1.075% | 117.585 ms | 66.563 ms |

The absolute savings are similar. The denominators differ. Isolated weighting took about 0.8 seconds for the control, while reading three pages took about 9.9 seconds. The two clocks cover different work and opportunities for overlap. We cannot infer how much GPU kernel time changed or add this percentage to earlier cache results.

[Protocol and proof](README.md) · [Full nanosecond results](../../coordination/WP-0077/summary.json) · [Records](evidence/) · [Checksums](../../coordination/WP-0077/checks.json)

## What changed

Both versions used the same WP-0071 full-refresh cache. The [first selection](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L353) already returns the 16 highest scores in descending order. A sorts again after shifting and halving them. In the [private B path](isolate.py) the threshold calculation uses that ordered row directly. A common shift and positive scale preserve order. The prefix moments, support rule and squared residuals are unchanged in real arithmetic. Both arms still compute all 16 weights before selecting 12 blocks. We applied the change only during decode. An unsorted input breaks the identity, as the [worked example](README.md#one-line-in-one-private-dependency) shows.

The comparison is against the original sort with the same cache, private wrapper, observer and autograd path. The stock output is a separate correctness reference. No timing comparison here measures both changes jointly against an uncached worker.

## What matched

- **Constructed cases.** On CPU and GPU, both variants matched native selection, bias and validity in all 200 route cases. They also matched each other on threshold and support and matched native priors in 15 ordered rows. Cases included cutoffs, sentinels, nonfinite replacement, masks, fallback and both signed-zero orders. In [one of two GPU zero tests](evidence/fixtures.json), sorting changed the shifted row's byte order while preserving numerical order. The threshold, support and output still matched. The CPU saw zero such changes. No zero permutation appeared on the actual workload.
- **Two excluded requests.** [A](evidence/trace-1.json) and [B](evidence/trace-2.json) matched at 210 decode steps across all 12 layers, including the page switches at zero-based indices 71 and 209. The diagnostic compared query and key history, completed summaries, scores, page masks, all 16 first indices and values, shifted rows, thresholds, integer supports, priors, validity, biases and attention. Each layer built eight tables and reused them 202 times. All 26 replay sequences including warm-up matched the captured prior bytes.
- **Every complete request.** The 16 timed requests dropped the inner probes. All 18 three-page requests reproduced the [archived stock result](../WP-0074/evidence/output-5.json) exactly, including 210 emitted IDs, text, page boundaries, blank third page, stop and monitored path. This preserves the original reading errors. No inference about improved OCR accuracy follows.

## How to read the measurements

One native Linux process used one RTX 5070 Ti. There was one warm request, the two diagnostics, then an excluded AB warm-up pair followed by 12 timed pairs. The isolated pass admitted eight complete-request pairs in the same worker. All scheduled attempts succeeded, with no retries or post hoc exclusions. Each pair compares adjacent A and B measurements. The saving is A minus B. Its percentage divides that difference by A. The median row summarizes each column independently. The total percentage divides total savings by total A time.

Two pairs in opposite order form a block. For the AB and BA savings $x,y$, the block saving $q=(x+y)/2$ cancels a constant additive drift per slot, and $r=(x-y)/2$ measures order sensitivity. Let $m$ be the median of $q$, $V$ the median absolute deviation from $m$ and $O$ the median of $|r|$. The [frozen rule](series.py) requires at least 10 of 12 or 7 of 8 wins with at most one nonwin per order, all positive blocks and $m>2\max(V,O)$. The same test with reversed signs identifies a slowdown. The threshold is a decision rule without confidence coverage. Nonlinear drift and carryover remain possible. Durations below are rounded only for display.

### Weighting on the captured rows

Each arm replayed the identical 2,520 resident rows in token and layer order. The timer includes the entire weighting function and the final device drain. It excludes capture, validation and receipt writes. The six blocks are the repetitions. Dividing the median block saving by 2,520 gives about **45.56 µs per call** averaged across the sequence. This includes host dispatch, allocation and waits.

| Pair | Order | A, ms | B, ms | A − B, ms | Paired saving |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | AB | 803.997 | 681.174 | +122.824 | +15.277% |
| 2 | BA | 835.723 | 730.548 | +105.175 | +12.585% |
| 3 | BA | 790.828 | 689.158 | +101.671 | +12.856% |
| 4 | AB | 796.590 | 708.786 | +87.804 | +11.023% |
| 5 | AB | 796.238 | 681.516 | +114.722 | +14.408% |
| 6 | BA | 801.868 | 685.318 | +116.549 | +14.535% |
| 7 | BA | 833.714 | 725.870 | +107.844 | +12.935% |
| 8 | AB | 835.510 | 730.627 | +104.883 | +12.553% |
| 9 | AB | 835.226 | 701.213 | +134.012 | +16.045% |
| 10 | BA | 818.629 | 699.244 | +119.385 | +14.584% |
| 11 | BA | 839.757 | 711.221 | +128.536 | +15.306% |
| 12 | AB | 848.457 | 726.628 | +121.828 | +14.359% |
| Median | | 826.171 | 705.000 | +115.636 | +14.383% |
| Total | | 9836.537 | 8471.303 | +1365.234 | +13.879% |

| Block | AB saving, ms | BA saving, ms | Mean saving q, ms | Half difference r, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +122.824 | +105.175 | +113.999 | +8.824 |
| 2 | +87.804 | +101.671 | +94.738 | -6.933 |
| 3 | +114.722 | +116.549 | +115.636 | -0.914 |
| 4 | +104.883 | +107.844 | +106.364 | -1.480 |
| 5 | +134.012 | +119.385 | +126.699 | +7.314 |
| 6 | +121.828 | +128.536 | +125.182 | -3.354 |

All six AB and all six BA pairs won. The median savings in those orders were 118.275 and 112.197 ms. With $V=9.409$ ms and $O=5.144$ ms, the median block saving cleared the required 18.819 ms.

### Complete requests

The full timer starts before rendering and includes setup, inference, restoration, image cleanup, parsing, observer verification, raw and output writes and the final device drain. The model was already loaded. Timing excludes admission and later comparison with the archived reference.

| Pair | Order | A, ms | B, ms | A − B, ms | Paired saving |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | AB | 10045.401 | 9741.028 | +304.373 | +3.030% |
| 2 | BA | 9879.886 | 9771.928 | +107.958 | +1.093% |
| 3 | BA | 9931.567 | 9762.880 | +168.688 | +1.699% |
| 4 | AB | 9841.235 | 9773.362 | +67.873 | +0.690% |
| 5 | AB | 9924.238 | 9791.193 | +133.045 | +1.341% |
| 6 | BA | 9904.506 | 9803.772 | +100.734 | +1.017% |
| 7 | BA | 9876.730 | 9772.383 | +104.346 | +1.056% |
| 8 | AB | 9873.393 | 9788.537 | +84.857 | +0.859% |
| Median | | 9892.196 | 9772.873 | +106.152 | +1.075% |
| Total | | 79276.957 | 78205.083 | +1071.874 | +1.352% |

| Block | AB saving, ms | BA saving, ms | Mean saving q, ms | Half difference r, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +304.373 | +107.958 | +206.166 | +98.207 |
| 2 | +67.873 | +168.688 | +118.280 | -50.407 |
| 3 | +133.045 | +100.734 | +116.889 | +16.155 |
| 4 | +84.857 | +104.346 | +94.602 | -9.745 |

B won four times in each order. The AB median saving was 108.951 ms and BA was 106.152 ms. The first block had the largest order effect. In that block, averaging 304.373 and 107.958 ms gives 206.166 ms, and half the difference is 98.207 ms. Across four blocks, $V=11.839$ ms and $O=33.281$ ms. The resulting 66.563 ms threshold is appreciably larger than in replay. All four block savings exceeded it, although the rule requires only a positive saving in every block and a median above the threshold.

## Where the time moved

Two descriptive checks after the run help interpret the size and consistency of the gain. Neither changed the decision rule.

1. **Interval between first choice and stop.** Split each paired request saving at those two token timestamps. The three intervals sum exactly within a pair. The middle interval, where this decode change is active, improved in all eight pairs. Its median saving was 109.812 ms. The median before the first choice was −0.137 ms, with four wins. The median after stop was +0.053 ms, with six wins. Separate medians need not add. Across all pairs the three totals were −0.328, +1,072.071 and +0.131 ms. This locates the change in elapsed time without identifying a specific kernel.
2. **Influence of one block.** The first control request took over 10 seconds. Remove each whole block once, keeping its two orderings together. The remaining median block saving ranged from 116.889 to 118.280 ms, above the recomputed variation and order thresholds in all four subsets. Removing the first block leaves 116.889 ms versus 32.311 ms. This checks sensitivity of the margin only. Each subset is too small to meet the original eight-pair design.

<details>
<summary>Reproduce the descriptive checks with CPython 3.12 from the repository root</summary>

```python
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import median

p = Path("docs/coordination/WP-0077/summary.json")
s = json.loads(p.read_text())
pairs, blocks = s["request"]["pairs"], s["request"]["blocks"]
pages = s["pages"][3:]
phases = []
for i, pair in enumerate(pairs):
    a, b = sorted(pages[2*i:2*i+2], key=lambda v: v["mode"])
    parts = [a[f]-b[f] for f in ("first_choice_ns","post_first_ns","tail_ns")]
    assert sum(parts) == pair["d"]
    phases.append(parts)
for col in zip(*phases):
    print(sum(v > 0 for v in col), median(col), sum(col))
for i in range(4):
    sample = blocks[:i]+blocks[i+1:]
    q = [F(b["AB"]+b["BA"],2) for b in sample]
    m = median(q)
    v = median(abs(t-m) for t in q)
    o = median(F(abs(b["AB"]-b["BA"]),2) for b in sample)
    print(i+1, m, 2*max(v,o))
```

Interval rows give win count, median and total in ns. Block rows give the omitted block number, remaining median and required margin in ns.

</details>

## Evidence and scope

[Opus /002](../../agent-reports/eld-owner-probe/WP-0077/002_2026-12-22_review_eld-owner-probe.md) admitted source `8b2e3ccdfa93362bcc4cad9a63f6aa822b059b4b`. The [release](../../coordination/WP-0077/release.json) at `8b9106ef072f011cfc082c425aa99b2f6d64e330` authorized one sequence of work. The [terminal receipt](evidence/terminal.json) covers 19 valid slots and 113 device observations. Peak Torch reservation was 7,134 MiB. The [separate return check](evidence/return.json) confirmed service and process exit, lock return and zero compute jobs. The installed environment, checkpoint, notices and rasters matched before and after. The 176 recorded files are pinned at `9eab87c565db3cd2f32dc4b71705b762cc6bf1ec`. The [offline checks](README.md#offline-reconstruction) verify retained data. They cannot reconstruct transient GPU tensors from hashes.

[Neon /003](../../agent-reports/eld-math-reviewer/WP-0077/003_2026-12-22_review_eld-math-reviewer.md) independently ran both offline checks, reconstructed the first block of each phase and accepted both decisions. The slowest B request (9,803.772 ms) was faster than the fastest A request (9,841.235 ms). The review's 1.19% divides the median block saving by the median A duration. Our primary percentage, 1.075%, is the prespecified median of the eight within-pair percentages.

I agree with the review's timing decision. Its explanation of diminishing first-pair gains is plausible. The records establish the pattern of order effects but cannot identify the cause. Similarly the reduced sample supports a sensitivity check only, and these measurements give no population-level test of equality.

## What to test next

**Check whether the saving repeats on the two other synthetic inputs used in [WP-0074](../WP-0074/findings.md).** All 210 steps here weighted 16 scores. The other inputs test a different case. For prompt length $P$ and zero-based decode step $j$, the number of scores entering Entmax is $M=\min(16,1+\lfloor(P+j)/32\rfloor)$. On [short prose](../WP-0074/evidence/output-1.json), $P=279$ and $j=0$ through $99$ yield widths 9–12. On the [materials order](../WP-0074/evidence/output-3.json), $j=0$ through $221$ with the same prompt length yields 9–16. Only the last 21 steps reach 16. These widths follow from the archived lengths. Their timings remain unmeasured here.

Keep full refresh and both private arms fixed. Adapt the diagnostic and replay checks to each actual row width without padding, require exact parity and judge each input separately under the same balanced comparison. Any mismatch would stop that test. A missed timing threshold would leave the saving unconfirmed for that input. This is a recommendation only. No successor, deployment or production edit was released.
