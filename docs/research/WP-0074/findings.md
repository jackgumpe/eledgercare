# Summary reuse helped all three Linux workloads

**Keep the WP-0071 full refresh as the research reference. Investigate block selection before preallocating history.** The cache was faster in all 18 paired requests, with the same checked internal values and exact stock outputs. The median saving ranged from 5.06% to 7.23% across three synthetic inputs. The speed result held on the three-page request. The ranking of the remaining work was less certain there.

[Method, proof and decision rules](README.md) · [Computed results](../../coordination/WP-0074/summary.json) · [All records](evidence/) · [Digest inventory](../../coordination/WP-0074/checks.json)

## How much time did the cache save?

A denotes stock and B denotes reuse. One resident worker processed each input in six adjacent pairs, three in each order. The clock runs from before rendering through durable output. Model load, warm-up, diagnostic comparisons and detailed profiles are separate. The unit for the last row is **one three-page request**.

| Synthetic input | Stock median, s | Cache median, s | Paired median saved, ms | Paired median saved, % | After first choice saved, ms | Wins on both clocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Short service note | 5.197 | 4.933 | 262.5 | 5.06 | 267.5 | 6/6 |
| Ruled materials order | 11.426 | 10.490 | 817.5 | 7.23 | 819.1 | 6/6 |
| Three inspection pages | 11.151 | 10.343 | 731.9 | 6.63 | 737.2 | 6/6 |

We subtracted B from A inside each pair, divided by the same A for percentages and then took medians. Subtracting the two independent medians would change the answer. For instance the first materials-order pair saved 625.1 ms and the last saved 443.9 ms, while the middle two sorted differences averaged 817.5 ms.

| Paired elapsed savings in ms | BA | AB | AB | BA | BA | AB | Stock range, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short | 213.6 | 346.7 | 267.3 | 257.0 | 257.7 | 342.5 | 230.5 |
| Order | 625.1 | 983.7 | 1,037.7 | 742.5 | 892.5 | 443.9 | 560.4 |
| Three pages | 227.5 | 906.0 | 693.1 | 845.4 | 742.8 | 721.0 | 395.5 |

Each paired median exceeded its own stock range. The smallest observed saving after the first choice was 221.8, 443.2 and 206.9 ms respectively. Both orderings improved in every case. The effect occurred primarily during decoding. No timed row failed or was discarded. These are repeat measurements in one process on one device, with three distinct inputs. The [original dense-page result](../WP-0071/findings.md) came from a different study. There is no pooled rate or guarantee on unseen documents.

All timed requests reached 7,134 MiB reserved by Torch. Peak allocated memory matched within each case, 6,955.46 MiB on the single pages and 6,971.82 MiB on the three-page request. Request peaks may hide changes in decode storage.

## Did the page mask follow the document?

**Yes, including at both switches with the existing table still in use.** The [inspection sequence](evidence/output-5.json) contains the first three pages of the four-page synthetic boundary source. The 827-token prompt was followed by 210 emitted IDs. Markers at response steps 0, 71 and 209 selected image blocks 0–8, 8–17 and 17–25 respectively. Blocks 8 and 17 contain image rows from two pages. The last response page contains only its marker, preserving the deliberately blank page.

At step 71 the absolute position was 898. The last refresh was at 896. At step 209 it was 1,036, following the refresh at 1,024. Neither switch triggered a rebuild. The router reused the stored summaries while recomputing the query and page mask. Both positions were among the 16 sampled hits as well as in the full [stock](evidence/trace-5.json) and [cached](evidence/trace-6.json) diagnostics.

| Input | Output IDs before stop | Checked layer visits per method | Builds with reuse | Hits with reuse |
| --- | ---: | ---: | ---: | ---: |
| Short | 100 | 1,200 | 48 | 1,152 |
| Order | 222 | 2,664 | 96 | 2,568 |
| Three pages | 210 | 2,520 | 96 | 2,424 |

Across 6,384 paired visits, the live comparisons matched on checked queries, append-only key history, completed summaries, presence, masked scores, page allowance, ordered selection, bias, validity and pre-cast attention. Each method's candidate masks also matched independent reconstruction. The active column may differ internally and must be masked. Seventeen eligible blocks competing for 16 places occurred in the [separate cutoff fixture](evidence/cutoff.json). The three-page window exposed at most ten matching image blocks per page.

All 48 results after warm-up matched their own stock output record, including source-linked rasters, ordered IDs, termination, raw text, parsed pages and the monitored path. Internal tensor checks ran in the diagnostic pairs only. Offline readers can verify the recorded digests but cannot regenerate the discarded tensor bytes from them.

**Matching stock preserves its errors.** For example the [printed short ticket](../../evaluation/WP-0015/dev/short/truth.json#L9) is `CL-I0O7`. Both versions emitted [`CL-1007`](evidence/output-1.json). The [printed route](../../evaluation/WP-0015/dev/boundary/truth.json#L9) is `MR-I1O`. Both emitted `MR-I10`. The inherited projection also retains level-tagged title markup in some parsed text. These spot checks distinguish equivalence from reading accuracy. We made no correction and ran no new accuracy study.

## Where the remaining time went

Each of two additional profiled cache runs per input sampled the same 16 non-refresh positions. The denominator in each column is the total time between consecutive token choices for those positions, including all layers. These are elapsed host intervals, including waits and monitoring. Sixteen positions in a single run do not constitute 16 independent trials.

| Share in the first and second profiles | Short | Order | Three pages |
| --- | ---: | ---: | ---: |
| Block selection | 17.02%, 17.22% | 17.20%, 17.22% | 17.32%, 17.38% |
| Router query/key projection and normalization | 8.91%, 8.94% | 8.96%, 8.81% | 8.91%, 8.62% |
| Expert dispatch, including sorting and combination | 7.90%, 7.78% | 7.79%, 7.87% | 7.80%, 7.93% |
| Main and router history updates | 1.22%, 1.23% | 1.20%, 1.21% | 1.21%, 1.21% |

Only the four requested groups are ranked. Other intervals include the main attention inputs and selected expert computations. For example actual selected expert calls occupied 11.24–11.55% of the sampled time separately from dispatch. A region's share cannot be read as a potential speedup.

**How much confidence should we put in the lead?** Compare the smaller of the two leads over second place with the larger absolute difference between a profiled sample time and the median of the six ordinary cached runs at the same steps. That difference captures both monitoring cost and drift. The [predeclared rule](README.md#which-work-remains-between-updates) makes this a descriptive ranking.

| Input | Smaller lead, ms | Larger timing shift, ms | Result |
| --- | ---: | ---: | --- |
| Short | 62.34 | 27.57 | Selection leads |
| Order | 63.20 | 61.93 | Selection leads by a narrow margin over the threshold |
| Three pages | 66.98 | 83.88 | Unresolved |

The three-page result precludes declaring one confirmed leader for every workload. A narrower observation still favors investigating selection before history. In a post-hoc comparison, the smaller selection lead over history was 121.35, 122.67 and 128.37 ms respectively. All three exceeded the corresponding observed shifts. Longer histories may behave differently.

## Recommended next comparison

The [team's provisional order](../WP-0068/README.md#recommended-order) puts history after summary reuse when the evidence leaves a tie. On these lengths I would move **block selection** ahead for a focused timing check. The [weighting step](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L353-L355) accounted for 53.02–53.85% of selection time across the six profiles. Choosing the top candidates occupied only 0.61–0.67% of the entire sample. Weighting alone led the query/key projection group by only 1.43–6.03 ms per sample, below the observed shifts.

The smallest discriminating test is a lighter, balanced comparison on the same three-page window with reuse active. Keep the current selection math. Time only the outer boundaries of selection and query/key preparation, with and without the inner weighting markers. Include both page changes, compare the same token intervals and require unchanged routes and outputs. If the lead disappears with fewer hooks, resolve measurement sensitivity first. If the lead survives, test the cost of weighting in isolation before choosing an optimization. Keep the history question open for substantially longer prefixes.

The [independent outcome reviewer](../../agent-reports/eld-math-reviewer/WP-0074/002_2026-12-22_review_eld-math-reviewer.md) reproduced the three paired decisions and agreed that the three-page profile does not establish a clear winner. The reviewer also noted a 6.2 ms median increase to the first choice on the short input. This limits the claim to complete requests and the measured post-first interval. Faster time to first choice was never a condition for advancement.

## Reproduction and custody

Use [the two offline commands](README.md#reproduce) to verify the 301 evidence files and rebuild the summary. This optional calculation reproduces the post-hoc comparisons in milliseconds and the weighting shares.

```sh
python3 -I -B - <<'PY'
import json
from pathlib import Path
s=json.loads(Path("docs/coordination/WP-0074/summary.json").read_bytes())
for name, data in s["cases"].items():
    profiles=data["profiles"]
    def gap(r,key):
        return (r["regions_ns"]["selection"]-r["regions_ns"][key])/1e6
    print(name, "smaller leads in ms",
          [round(min(gap(r,k) for r in profiles),3)
           for k in ("projection_norm","expert_dispatch","history")],
          "largest shift",round(max(abs(r["shift_ns"]) for r in profiles)/1e6,3))
    for r in profiles:
        t=r["detail_ns"]
        print("weighting share of selection",round(100*t["weighting"]/r["regions_ns"]["selection"],2),
              "lead vs projection ms",round((t["weighting"]-t["projection_norm"])/1e6,3))
PY
```

[First source review](../../agent-reports/eld-owner-probe/WP-0074/001_2026-12-22_review_eld-owner-probe.md) caught a final deadline tied to request 11. The [independently checked fix](../../agent-reports/eld-owner-probe/WP-0074/004_2026-12-22_review_eld-owner-probe.md) uses the final scheduled request and landed before GPU admission. Frozen source `2e8fb16c7afe6b18098795f01a5faf366394b68b`, [release](../../coordination/WP-0074/release.json) `dc9853be827131f8e9b5650372fcc93ba8de265a`, evidence `a092333063b0fa17f1c20f5612946ffcdabd52b0`. The [lease was returned](evidence/return.json). No product or stored model change and no further execution released.
