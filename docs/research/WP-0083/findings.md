# Which history operation should change first?

**Keep native history storage and conversion for now.** In all 24 detailed windows the host spent longest in the main key and value update, then the FP32 conversions, then the router append. In the one GPU trace the conversions used the most kernel time of the three. None of the six locations met the [predeclared sensitivity test](README.md#what-can-distinguish-the-three-operations). The observations identify real repeated work. They leave the effect of removing it on a complete request unresolved.

We used the same one-page materials order and three-page inspection, full summary refresh at block boundaries, ordered Entmax and native expert dispatch. All 21 slots completed, including the stock warm-up. All 20 subsequent outputs matched [archived order](../WP-0074/evidence/output-3.json) or [archived inspection](../WP-0074/evidence/output-5.json) byte for byte. This includes prompts, generated IDs, text, page transitions, natural stop, guard and parse records. No attempt was replaced or excluded for its timing. No algorithm changed between observation modes.

## Which bytes are real?

[Astra's derivation](../../agent-reports/eld-rd-carbon/WP-0083/001_2026-12-23_research_eld-rd-carbon.md) predicted a ratio of 10 to 1 to 20. In [order](evidence/trace-1.json) and [inspection](evidence/trace-2.json) the excluded layout checks found distinct contiguous results on every one of 5,184 layer visits. Both BF16 main tensors began with transposed strides. For prompt length P their strides in elements were (1,280P, 128, 1,280, 1), and the FP32 router strides were (128P, 128, 1). Seed offsets were zero throughout. The live checks covered the transposed seeds that [Opus](../../agent-reports/eld-owner-probe/WP-0083/002_2026-12-23_review_eld-owner-probe.md) identified as missing from the synthetic CPU exercise.

| Input | Old rows per layer | New rows per layer | Main append GB | Router append GB | Conversion GB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Order | 86,469 | 222 | 5.326 | 0.533 | 10.653 |
| Inspection | 195,615 | 210 | 12.031 | 1.203 | 24.063 |

Each GB represents a billion bytes of logical writes, including the new rows of all 12 layers. For example, on inspection, 12 × (195,615 + 210) × 10,240 = 24,062,976,000 bytes of FP32 conversion outputs, including 24,037,171,200 for prior rows. This is cumulative materialization across steps. It says little about physical traffic, peak storage or what a consumer would save with a different layout.

## Does the lead survive timing variation?

Each row averages four light (L) and four detailed (H) eight-step windows at the same center. Times are milliseconds. The three operation columns are H host intervals. The gap is the **smallest** main lead over either rival within an H reading. The shift is the **largest absolute** H minus L elapsed difference in a matched pair. Require gap strictly above shift at every center.

| Document and center | L | H | Main | Router | Casts | Min gap | Max shift | Clears |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Order 288 | 393.399 | 385.498 | 2.710 | 1.579 | 2.069 | 0.615 | 26.062 | No |
| Order 384 | 381.835 | 391.065 | 2.759 | 1.653 | 2.115 | 0.591 | 21.404 | No |
| Order 480 | 383.616 | 389.880 | 2.642 | 1.697 | 2.126 | 0.444 | 19.804 | No |
| Inspection 832 | 384.126 | 383.468 | 2.664 | 1.555 | 2.075 | 0.483 | 14.586 | No |
| Inspection 928 | 388.017 | 378.768 | 2.602 | 1.608 | 2.085 | 0.468 | 18.732 | No |
| Inspection 1024 | 376.374 | 395.114 | 2.740 | 1.704 | 2.139 | 0.546 | 46.995 | No |

The smallest variation threshold was 14.586 ms. Even the largest minimum lead was only 0.615 ms. Opus anticipated low power from older native windows. The control combines monitoring overhead and ordinary variation. It cannot estimate either component separately.

**A check on that interpretation.** At center 1024, [slot 8](evidence/trace-8.json) took 46.249 ms longer than [slot 18](evidence/trace-18.json) with exactly the same detailed monitoring. All eight steps were slower. Together the three history regions differed by only 0.780 ms, selection by 8.578 ms and time outside all eight regions by 26.540 ms. This comparison of extremes within H is descriptive. It illustrates how a whole-window shift can swamp a stable local ordering. It does not explain the disturbance or replace the decision rule.

### Where the sampled time went

Shares below divide summed H host intervals by summed eight-step elapsed times across the twelve ordinary H windows for each document. Each row covers 96 steps, with 1,152 attention layer visits and 1,056 expert count reads. The history column repeats the sum of the first three before rounding. Other includes projections, expert work, token selection, gaps, callbacks and any waits there. The [source boundaries](README.md#what-can-distinguish-the-three-operations) determine what was charged to each region.

| Host share in % | Main | Router | Casts | Scores | Selection | Mask | Attention math | Count | Other | History |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Order | 0.70 | 0.42 | 0.54 | 7.19 | 16.13 | 5.90 | 4.11 | 0.79 | 64.22 | 1.66 |
| Inspection | 0.69 | 0.42 | 0.54 | 7.25 | 16.17 | 5.91 | 4.12 | 0.82 | 64.07 | 1.66 |

For the order, 77.395 ms of 4,665.771 ms fell in the history brackets. For inspection it was 76.691 ms of 4,629.398 ms. This is about **1.66% on each document**, even with 22,284 versus 9,228 old rows per layer per H request in the sampled positions. A fixed cost per call could produce this pattern. Asynchronous work hiding behind a consumer or synchronization could also flatten it. Neither figure is a speedup estimate or a bound on what changing storage would save.

### Refresh and reuse

The entries below are mean microseconds per step summed across all 12 layers. The center refreshes the table. Twelve refresh steps and 84 reuse steps contribute per document. Scores include both table handling and current scoring. The reuse and refresh steps occupy different positions, so their difference cannot isolate the cost of rebuilding.

| Document | Region | Refresh | Reuse |
| --- | --- | ---: | ---: |
| Order | main | 344.4 | 337.0 |
| Order | index | 208.9 | 204.8 |
| Order | casts | 266.4 | 262.5 |
| Order | scores | 7039.0 | 2988.3 |
| Inspection | main | 341.9 | 332.4 |
| Inspection | index | 203.1 | 202.8 |
| Inspection | casts | 263.6 | 262.3 |
| Inspection | scores | 6938.8 | 3002.0 |

### Every paired shift

Signed H minus L in milliseconds. Early, middle and late refer to the centers above in ascending order for that document. Full duration includes input rendering through final synchronization. [All 21 individual durations](../../coordination/WP-0083/summary.json) remain available. The layout, warm-up and two extra inspection requests do not enter these comparisons.

| Document | Slots | Order | Early | Middle | Late | Full request |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Order | 3–4 | LH | -25.400 | 21.404 | 19.804 | 317.326 |
| Order | 9–10 | HL | 8.263 | 12.418 | -7.080 | 45.123 |
| Order | 13–14 | LH | 11.595 | -2.078 | 14.088 | -29.180 |
| Order | 15–16 | HL | -26.062 | 5.174 | -1.757 | 39.020 |
| Inspection | 5–6 | HL | 11.598 | -18.732 | -2.419 | 44.799 |
| Inspection | 7–8 | LH | 0.267 | -14.101 | 46.995 | 255.345 |
| Inspection | 11–12 | HL | 0.088 | -7.577 | 21.615 | 134.456 |
| Inspection | 17–18 | LH | -14.586 | 3.413 | 8.769 | 129.980 |

### Within-document growth

For each operation take the late minus early H time within each of the four requests in the order above. The limit is the maximum absolute late minus early change in the paired H minus L shifts. The smallest increase must exceed that limit. Units are milliseconds.

| Document | Operation | First | Second | Third | Fourth | Limit | Clears |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Order | main | -0.011 | -0.319 | -0.070 | 0.132 | 45.204 | No |
| Order | index | 0.102 | -0.002 | 0.132 | 0.238 | 45.204 | No |
| Order | casts | 0.080 | -0.062 | 0.023 | 0.190 | 45.204 | No |
| Inspection | main | -0.096 | 0.271 | 0.082 | 0.046 | 46.728 | No |
| Inspection | index | 0.049 | 0.340 | 0.121 | 0.086 | 46.728 | No |
| Inspection | casts | -0.042 | 0.261 | 0.019 | 0.020 | 46.728 | No |

The inspection router append rose in all four comparisons. Its smallest rise was only 0.049 ms. Keep this as an observation to revisit at larger prefixes. No inference about growth clears the screen.

## Does device work reach the next count read?

All rows below cover inspection positions 1021 through 1028, in milliseconds. Slots 5, 8, 11 and 18 are ordinary H. Slot 19 is a separate H reference. Slot 20 adds the GPU tracer with two flanking steps per side omitted from analysis.

| Slot | Window | Main | Router | Casts | Count read |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 | 381.805 | 2.644 | 1.653 | 2.059 | 3.363 |
| 8 | 427.081 | 2.999 | 1.846 | 2.296 | 4.120 |
| 11 | 390.737 | 2.683 | 1.656 | 2.138 | 3.366 |
| 18 | 380.832 | 2.633 | 1.663 | 2.066 | 3.072 |
| 19 | 380.690 | 2.605 | 1.643 | 2.077 | 2.940 |
| 20 | 556.637 | 3.773 | 2.126 | 3.270 | 3.527 |

Slot 19 was 14.424 ms below the four ordinary H readings' mean and just 0.142 ms below their minimum. With tracing, the window grew by **175.948 ms (46.22%)** from slot 19. The host ordering held. In the traced window, 24,548 launches joined one to one to device kernels, with 88 nested 512-byte device-to-host count transfers. The union of all kernel intervals was 49.013 ms. The rest of elapsed time can include other device activity, host work, tracing and waits.

| Operation | Kernels | Sum of durations in ms | Ended after host exit | Unfinished at next count entry | Combined read overlap in ns |
| --- | ---: | ---: | ---: | ---: | ---: |
| main | 192 | 0.898 | 86 | 0 | 0 |
| index | 96 | 0.204 | 0 | 0 | 0 |
| casts | 192 | 1.279 | 96 | 0 | 0 |

The casts had the longest aggregate device duration among the three despite a shorter host span than main. Of 480 history kernels, 182 ended after their host region, but zero were still running at the following count entry. This rules out those particular kernels remaining in flight then in this trace. It leaves open delays before that point, such as a cast delaying its immediate matrix multiplication. The substantial tracer perturbation prevents carrying the absence of overlap into untraced requests.

## Independent reconstruction

[Neon](../../agent-reports/eld-math-reviewer/WP-0083/003_2026-12-23_review_eld-math-reviewer.md) independently accepted the records and recommended deferring any history rewrite. I checked two points against the [machine-readable results](../../coordination/WP-0083/summary.json). The report's phrase “failed at 0/6” reverses the label. All six `separated` fields are false, so **zero passed and six failed**. This agrees with the reviewer's numerical gaps and disposition. Also, the 49.013 ms sum equals the union for the joined kernels. That equality concerns those kernels alone. It cannot exclude overlap with transfers or host work. The 2.382 ms of history kernel activity represents 4.86% of that traced kernel union. Mixing traced kernel times with untraced elapsed time would give no estimate of the recoverable share.

The detailed request was longer in seven of eight pairs, totaling 936.868 ms extra across all eight. As Neon pointed out, this reinforces the need for a control without a change of observer. The two observation modes both use the same history implementation.

## Next decision

I would park a buffer rewrite on these two inputs. The router append was the smallest measured span in every H window and had the least device time in the one trace. The main update and casts would need their own consumer checks. [Priority four](../WP-0082/findings.md#next-decision) has already had its separate comparison. I recommend screening [priority five](../WP-0068/README.md#recommended-order) next by identifying one independent CPU input available early enough to beat the issuing thread after contention and handoff. If there is no such input, record that decision and move to the [larger document and page checkpoint](../WP-0081/scale-checkpoint.md). At that checkpoint retain history length and storage costs alongside the end-to-end comparison with unmodified Linux.

Before revisiting history, the smallest useful observation is a timing control at one fixed prefix. On inspection positions 1021–1028 compare two ordinary light readings and two readings with only the history brackets enabled, with the order reversed on a second pass. Keep native operations, compare the same steps, and count all attempts. If the light repeats alone vary more than the observed half-millisecond lead, a whole-window timing screen is too coarse for that question. If the lighter probes change the local ordering, the full monitoring path is implicated. Either result leaves a speed claim dependent on a separate one-change test that advances the consumer and the whole request while paying for seeding and reset. No new run is authorized here.

## Verification

[Plan and guards](../../coordination/WP-0083/plan.md) · [Source review](../../coordination/WP-0083/source-review.json) · [Exact release](../../coordination/WP-0083/release.json) · [Evidence inventory](../../coordination/WP-0083/checks.json) · [Return](evidence/return.json) · [Independent review](../../agent-reports/eld-math-reviewer/WP-0083/003_2026-12-23_review_eld-math-reviewer.md).

From the product root with CPython 3.12, these checks require no model, device or network access.

```bash
python3 -I -B docs/research/WP-0083/check.py
python3 -I -B docs/research/WP-0083/report.py | cmp - docs/coordination/WP-0083/summary.json
```

The comparison of equally monitored windows can be reproduced from the recorded choices and marks. Each mark labels the interval up to the next one. Dispatch and post-attention marks delimit regions and never contribute by themselves.

```python
from collections import Counter
from itertools import pairwise
from pathlib import Path
import json

def final_window(slot):
    path = Path(f"docs/research/WP-0083/evidence/trace-{slot}.json")
    t = json.loads(path.read_bytes())
    elapsed = [b[0]-a[0] for a,b in pairwise(t["choices"][194:203])]
    totals = Counter()
    for p in range(1021,1029):
        for (a,name),(b,_) in pairwise(t["marks"][str(p)]):
            if name in ("main","index","casts","scores","selection","mask","math","count"):
                totals[name] += b-a
    totals["other"] = sum(elapsed)-sum(totals.values())
    return elapsed,totals

a,x = final_window(8)
b,y = final_window(18)
assert all(i>j for i,j in zip(a,b,strict=True))
print((sum(a)-sum(b))/1e6, {k:(x[k]-y[k])/1e6 for k in x})
```
