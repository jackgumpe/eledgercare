# Skipping the Entmax sort helped the materials order. The short page was inconclusive.

**Keep the ordered-input change as a research candidate.** Both one-page inputs reproduced the original outputs exactly. Both showed a repeatable saving in the weighting function. The complete materials order finished faster in all eight pairs, saving a median **126.896 ms (1.257%)**. Short prose finished faster in six pairs. Its median saving of **56.431 ms (1.177%)** did not meet the prespecified requirements for consistency.

| Linux input | Weighting widths | Weighting median saving | Complete request median saving | Faster requests | Decision on requests |
| --- | ---: | ---: | ---: | ---: | --- |
| Short prose | 9–12 | 13.970% | 56.431 ms · 1.177% | 6/8 | Unresolved |
| Materials order, page 7 | 9–16 | 13.550% | 126.896 ms · 1.257% | 8/8 | Passed |
| [Three pages, previous study](../WP-0077/findings.md) | 16 | 14.383% | 106.152 ms · 1.075% | 8/8 | Passed |

Each row stands alone. Percentages are medians of the savings divided by the original time within each pair. The third row gives context from a different run. No pooled estimate, added cache percentage or accuracy improvement follows from this comparison.

[Protocol](README.md) · [Design and prediction](../../agent-reports/eld-rd-carbon/WP-0078/001_2026-12-22_research_eld-rd-carbon.md) · [All times in nanoseconds](../../coordination/WP-0078/summary.json) · [Raw records](evidence/) · [Checksums](../../coordination/WP-0078/checks.json)

## Why the page decisions differ

A retains the original threshold sort. B skips that sort only on the private decode path where top-k has already sorted the scores. Both keep WP-0071 summary reuse. The first selection, arithmetic, full weighting window, 12-block limit and attention remain the same. The [original argument and unsorted counterexample](../WP-0077/README.md#one-line-in-one-private-dependency) explain why the shortcut is limited to this caller.

For each adjacent pair, saving is A time minus B time. An AB pair and a BA pair form a block. With savings $x$ in AB order and $y$ in BA order, use their mean $q=(x+y)/2$ and half-difference $r=(x-y)/2$. The mean cancels constant linear drift across slots. Let $m$ be the median block mean, $V$ the median absolute deviation of block means from $m$, and $O$ the median of $|r|$. Require at least 10 of 12 wins locally or 7 of 8 on the request, at most one nonwin in either order, every block positive and $m>2\max(V,O)$. Reverse the signs for slowdown. Otherwise the result is unresolved. This is a repeatability rule without a confidence bound.

| Comparison | AB wins | BA wins | Positive blocks | m, ms | V, ms | O, ms | m must exceed, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short weighting | 6/6 | 6/6 | 6/6 | 53.699 | 4.503 | 5.398 | 10.796 |
| Order weighting | 6/6 | 6/6 | 6/6 | 114.844 | 8.862 | 10.887 | 21.774 |
| Short request | 2/4 | 4/4 | 4/4 | 55.134 | 37.031 | 30.309 | 74.062 |
| Order request | 4/4 | 4/4 | 4/4 | 141.033 | 59.367 | 23.267 | 118.735 |

**Short prose.** Both losses occurred when A ran first. Pair 4 lost 2.527 ms and pair 5 lost 21.884 ms. The four block savings ranged from 8.654 to 114.232 ms. Although every block favored B, the win count, per-order count and margin each failed. This leaves a complete-request saving unconfirmed. The data also fail the slowdown rule.

**Materials order.** All eight gains were positive, from 58.288 to 331.982 ms. The AB and BA median savings were 126.836 and 126.896 ms respectively. In the first block, averaging 191.977 and 173.837 ms yields 182.907 ms, with a 9.070 ms half-difference. The median across all four blocks cleared the threshold by 22.299 ms. This supports the change for this page and setup.

## What matched

The excluded GPU fixtures covered 200 routing cases, 15 ordered weighting rows and 15 additional eligibility and cutoff checks. One of the two signed-zero tests showed an internal byte permutation during sorting. The downstream threshold, integer support and priors still matched. No such permutation occurred on the actual pages.

| Comparison | IDs before stop | Diagnostic visits | FP32 values per input or prior sequence | Cache builds / hits per layer | Diagnostics and replay |
| --- | ---: | ---: | ---: | ---: | --- |
| Short | 100 | 1,200 | 12,924 | 4 / 96 | [A](evidence/trace-1.json) · [B](evidence/trace-2.json) · [Replay](evidence/short/replay.json) |
| Order | 222 | 2,664 | 33,804 | 8 / 214 | [A](evidence/trace-19.json) · [B](evidence/trace-20.json) · [Replay](evidence/order/replay.json) |

The two diagnostics per input compared queries and append-only keys, completed summaries, scores and page masks, full first indices, shifted values, threshold, support, priors, validity, bias and attention. Rows stayed in step and layer order at their natural widths. Every sequence reproduced its diagnostic prior bytes. Comparing flattened bytes only after checking each row boundary prevents a width change from passing on a matching total count.

All 18 short and all 18 order outputs matched the corresponding WP-0074 [short](../WP-0074/evidence/output-1.json) and [order](../WP-0074/evidence/output-3.json) records byte for byte. This includes token IDs, text, parsing, stop, monitored route and source-linked rasters. It also preserves existing reading errors, such as the [short ticket](../WP-0074/findings.md) previously read as `CL-1007` instead of `CL-I0O7`. Inner tensor probes were absent in timed requests.

## Full measurements

One resident worker ran an excluded warm request and the fixtures. For each page two excluded diagnostics preceded one excluded AB replay warm-up. The 12 timed weighting pairs passed on each input, admitting the eight complete-request pairs for that input. No failure, timeout, abstention or retry occurred.

The replay clock includes whole calls in a Python loop and a final device drain. The request clock spans rendering through setup, inference, cleanup, parsing, raw and output writes and device completion. The model was already loaded. Timing excludes the later stock comparison. Tables give elapsed milliseconds rounded for display. Medians are independent per column. Each total percentage divides the total saving by total A time.

### Short prose, complete request

| Pair | Order | A, ms | B, ms | A − B, ms | Paired saving |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | AB | 4815.755 | 4705.554 | +110.201 | +2.288% |
| 2 | BA | 4783.598 | 4728.368 | +55.230 | +1.155% |
| 3 | BA | 4807.509 | 4749.877 | +57.632 | +1.199% |
| 4 | AB | 4702.098 | 4704.625 | -2.527 | -0.054% |
| 5 | AB | 4761.441 | 4783.325 | -21.884 | -0.460% |
| 6 | BA | 4756.878 | 4717.687 | +39.191 | +0.824% |
| 7 | BA | 4777.696 | 4700.507 | +77.189 | +1.616% |
| 8 | AB | 4874.085 | 4722.811 | +151.274 | +3.104% |
| Median | | 4780.647 | 4720.249 | +56.431 | +1.177% |
| Total | | 38279.060 | 37812.754 | +466.306 | +1.218% |

| Block | AB saving, ms | BA saving, ms | Mean saving q, ms | Half difference r, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +110.201 | +55.230 | +82.715 | +27.486 |
| 2 | -2.527 | +57.632 | +27.553 | -30.079 |
| 3 | -21.884 | +39.191 | +8.654 | -30.538 |
| 4 | +151.274 | +77.189 | +114.232 | +37.042 |

### Materials order, complete request

| Pair | Order | A, ms | B, ms | A − B, ms | Paired saving |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | AB | 10200.159 | 10008.182 | +191.977 | +1.882% |
| 2 | BA | 10141.963 | 9968.126 | +173.837 | +1.714% |
| 3 | BA | 10227.778 | 10091.154 | +136.624 | +1.336% |
| 4 | AB | 10257.458 | 10195.762 | +61.696 | +0.601% |
| 5 | AB | 10209.931 | 10151.643 | +58.288 | +0.571% |
| 6 | BA | 9943.945 | 9873.889 | +70.056 | +0.705% |
| 7 | BA | 9944.790 | 9827.623 | +117.168 | +1.178% |
| 8 | AB | 10128.238 | 9796.256 | +331.982 | +3.278% |
| Median | | 10171.061 | 9988.154 | +126.896 | +1.257% |
| Total | | 81054.262 | 79912.635 | +1141.628 | +1.408% |

| Block | AB saving, ms | BA saving, ms | Mean saving q, ms | Half difference r, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +191.977 | +173.837 | +182.907 | +9.070 |
| 2 | +61.696 | +136.624 | +99.160 | -37.464 |
| 3 | +58.288 | +70.056 | +64.172 | -5.884 |
| 4 | +331.982 | +117.168 | +224.575 | +107.407 |

<details>
<summary>All 24 paired weighting measurements and 12 blocks</summary>

### Short prose, 1,200 weighting calls

Median saving by order was 54.186 ms for AB and 47.586 ms for BA.

| Pair | Order | A, ms | B, ms | A − B, ms | Paired saving |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | AB | 373.084 | 321.123 | +51.961 | +13.927% |
| 2 | BA | 370.890 | 327.221 | +43.669 | +11.774% |
| 3 | BA | 388.677 | 320.317 | +68.360 | +17.588% |
| 4 | AB | 379.211 | 326.076 | +53.136 | +14.012% |
| 5 | AB | 394.772 | 339.407 | +55.366 | +14.025% |
| 6 | BA | 392.024 | 334.784 | +57.239 | +14.601% |
| 7 | BA | 371.979 | 330.043 | +41.936 | +11.274% |
| 8 | AB | 377.153 | 321.917 | +55.236 | +14.646% |
| 9 | AB | 399.500 | 324.215 | +75.285 | +18.845% |
| 10 | BA | 373.247 | 333.345 | +39.902 | +10.690% |
| 11 | BA | 373.468 | 321.965 | +51.504 | +13.791% |
| 12 | AB | 374.576 | 323.889 | +50.687 | +13.532% |
| Median | | 375.865 | 325.146 | +52.548 | +13.970% |
| Total | | 4568.582 | 3924.302 | +644.281 | +14.102% |

| Block | AB saving, ms | BA saving, ms | Mean saving q, ms | Half difference r, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +51.961 | +43.669 | +47.815 | +4.146 |
| 2 | +53.136 | +68.360 | +60.748 | -7.612 |
| 3 | +55.366 | +57.239 | +56.303 | -0.937 |
| 4 | +55.236 | +41.936 | +48.586 | +6.650 |
| 5 | +75.285 | +39.902 | +57.593 | +17.692 |
| 6 | +50.687 | +51.504 | +51.095 | -0.408 |

### Materials order, 2,664 weighting calls

Median saving by order was 116.026 ms for AB and 113.144 ms for BA.

| Pair | Order | A, ms | B, ms | A − B, ms | Paired saving |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | AB | 833.812 | 724.560 | +109.252 | +13.103% |
| 2 | BA | 868.814 | 736.454 | +132.360 | +15.235% |
| 3 | BA | 837.948 | 742.983 | +94.965 | +11.333% |
| 4 | AB | 853.253 | 730.453 | +122.801 | +14.392% |
| 5 | AB | 832.717 | 730.038 | +102.679 | +12.331% |
| 6 | BA | 862.165 | 751.908 | +110.257 | +12.788% |
| 7 | BA | 828.770 | 720.411 | +108.359 | +13.075% |
| 8 | AB | 843.413 | 755.494 | +87.918 | +10.424% |
| 9 | AB | 875.470 | 746.263 | +129.207 | +14.759% |
| 10 | BA | 844.733 | 725.556 | +119.177 | +14.108% |
| 11 | BA | 828.990 | 712.959 | +116.031 | +13.997% |
| 12 | AB | 863.368 | 711.180 | +152.188 | +17.627% |
| Median | | 844.073 | 730.245 | +113.144 | +13.550% |
| Total | | 10173.451 | 8788.258 | +1385.193 | +13.616% |

| Block | AB saving, ms | BA saving, ms | Mean saving q, ms | Half difference r, ms |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +109.252 | +132.360 | +120.806 | -11.554 |
| 2 | +122.801 | +94.965 | +108.883 | +13.918 |
| 3 | +102.679 | +110.257 | +106.468 | -3.789 |
| 4 | +87.918 | +108.359 | +98.138 | -10.220 |
| 5 | +129.207 | +119.177 | +124.192 | +5.015 |
| 6 | +152.188 | +116.031 | +134.109 | +18.078 |

</details>

## What the timestamps can explain

The two isolated savings are similar per call. Dividing the median block saving by calls per sequence gives 44.75 µs on short prose and 43.11 µs on the order. The prior three-page study measured 45.56 µs. Each figure includes Python dispatch and device overlap under replay conditions. It cannot predict how much of that time a complete request will recover.

Two descriptive checks help explain the whole-request measurements. Neither was used to select a winner.

1. **Where the differences arose.** Split each request at the first token choice and the stop decision. The interval between them improved in seven short-page pairs (median 56.449 ms) and all eight order pairs (median 128.236 ms). In short pair 4 the middle interval improved 1.679 ms, while the earlier and later intervals together cost 4.205 ms. In pair 5 the middle interval itself lost 20.501 ms. The two losses cannot both be explained by setup time alone. These clocks do not identify their cause.
2. **Sensitivity to a single block.** Omit each block in turn and recompute the margin on the three remaining blocks. On the order, all four reduced samples still clear their recalculated margins, including the subset excluding the largest gain (99.160 ms against 69.976 ms). On short prose only two do. These are sensitivity checks on the margin. No six-pair subset can replace the original eight pairs.

<details>
<summary>Reproduce the interval and sensitivity checks with CPython 3.12 at repository root</summary>

```python
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import median

s = json.loads(Path("docs/coordination/WP-0078/summary.json").read_text())
for name,result in s["cases"].items():
    r = result["request"]
    if r is None:
        continue
    print(name)
    pages = [p for p in s["pages"] if p["case"]==name and p["mode"] in "AB"]
    parts = []
    for i,p in enumerate(r["pairs"]):
        a,b = sorted(pages[2*i:2*i+2],key=lambda p:p["mode"])
        row = [a[k]-b[k] for k in ("first_choice_ns","post_first_ns","tail_ns")]
        assert sum(row)==p["d"]
        parts.append(row)
        if p["d"]<=0:
            print("nonwin", i+1, row)
    for col in zip(*parts):
        print("phase",sum(t>0 for t in col),median(col),sum(col))
    q = [F(b["AB"]+b["BA"],2) for b in r["blocks"]]
    h = [F(abs(b["AB"]-b["BA"]),2) for b in r["blocks"]]
    m = median(q)
    print("median block, twice variation, twice order effect",
          m,2*median(abs(z-m) for z in q),2*median(h))
    for i in range(4):
        other = q[:i]+q[i+1:]
        center = median(other)
        variation = median(abs(x-center) for x in other)
        gap = median(h[:i]+h[i+1:])
        print("omit block", i+1, center, 2*max(variation,gap))
```

The interval rows list wins, median and sum in nanoseconds for the interval before first choice, the interval through stop and the time after stop. Omission rows give block number, remaining median and threshold in nanoseconds.

</details>

## Review and scope

[Opus /002](../../agent-reports/eld-owner-probe/WP-0078/002_2026-12-22_review_eld-owner-probe.md) admitted source `9dd0cae07f89bdd0eae7ecaf5c236c7da0f79ca4`. The [release](../../coordination/WP-0078/release.json) at `0dbfb31c081e84633a5eb941875dd41a7e61c6d0` covered one Linux process on one RTX 5070 Ti. The [terminal record](evidence/terminal.json) reports 37 valid slots and 164 device observations. Peak Torch reservation was 7,144 MiB. The [return check](evidence/return.json) verified process and service exit, lock return and zero compute jobs. The installed environment, model and raster checks matched before and after. The 338 evidence files at `7df5bdcc2e63f254c7c2c716434529666ccae785` support [offline reconstruction](README.md#offline-verification). Discarded GPU rows cannot be re-created from their hashes.

[Neon /003](../../agent-reports/eld-math-reviewer/WP-0078/003_2026-12-22_review_eld-math-reviewer.md) independently reproduced both page decisions and verified the records. The reviewer flagged the modest order-page margin and the change in absolute latency around slots 31–34. The sensitivity check above confirms that the margin still clears its threshold without the fourth block. The short-page variation is large relative to the isolated gain. The records cannot identify the source of that variation.

**Close this comparison.** The evidence supports a local benefit across the tested widths as encountered on these inputs. A whole-request saving passed for the materials order and previously for three pages. The short-page decision stays open on performance. Page length, content, width and fixed execution order vary together. We cannot infer a break-even length or benefit at each individual width. Keep the same ordered caller and full weighting window as a research candidate. For future comparisons, keep the choice of sort identical in both arms. No further run, checkpoint change or production integration is released.
