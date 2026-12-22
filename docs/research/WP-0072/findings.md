# Computing each block once preserved the result but did not shorten the page

**Keep the [WP-0071 full refresh](../WP-0071/findings.md) as the Linux research baseline.** The incremental method processed 89.74% fewer block slots and matched the checked stock calculations on this synthetic page. It took longer in all four page pairs, with a median paired difference of 45.42 ms (0.27%). The full-refresh page times themselves spanned 514.85 ms. The experiment found no reason to replace the simpler cache. Four pairs do not establish a general slowdown.

[Method, proof and decision rules](README.md) · [Computed results](../../coordination/WP-0072/summary.json) · [Individual receipts](evidence/) · [File digests](../../coordination/WP-0072/checks.json)

## Fewer block reductions, same number of updates

The earlier 7.49% result compared a full refresh once per query block with the original per-token computation. This experiment asks how much further we can go **after that change**. A uses the full refresh. B replaces only the summary table update with [incremental storage](incremental.py). The original stock function serves as the numerical reference. The three diagnostic calls carry blocking copies and are excluded from timing.

| Per dense request, across 12 layers | A · full refresh | B · incremental |
| --- | ---: | ---: |
| Decode steps per layer | 363 | 363 |
| Calls to build summaries | 156 | 156 |
| Block slots reduced, including padding | 2,340 | 240 |
| Previously computed mean columns copied on growth | 0 | 180 |
| Peak Torch allocated / reserved | 6,955.46 / 7,134 MiB | 6,955.46 / 7,134 MiB |

**What changed.** At position 279 the table width is 9. B computes the eight complete blocks using their 256 keys. It leaves column 8 zero. When the next block begins at 288, B computes column 8 from keys 256 through 287 and leaves column 9 zero. The only growth after initial allocation occurs at 512, when capacity doubles from 16 to 32 and the first 15 columns are copied. The [observed full refresh](evidence/trace-4.json) reduced 9+10+…+21 = 195 slots per layer. The [incremental version](evidence/trace-5.json) reduced 8+12 = 20 per layer. The count includes the padded active block for A and excludes the placeholder for B. The count describes inputs to the reduction. It cannot tell us what fraction of total instructions or GPU time was saved.

For fixed block and feature sizes the [cumulative construction work](README.md#work-bound-and-what-it-cannot-predict) grows linearly in completed blocks for B, including geometric growth copies, and quadratically from a fixed initial block for A. Both still call the reduction at every boundary. Both recompute current scores, eligibility, selection and attention every step. The measured peaks do not imply identical storage. At final width the buffers for means and presence alone hold 32 × 513 bytes per layer for B versus 21 × 513 for A, a difference of 67,716 bytes across layers, before allocator rounding and temporaries.

## Did the changed reduction shape affect decisions?

[Opus](../../agent-reports/eld-owner-probe/WP-0072/001_2026-12-22_review_eld-owner-probe.md) highlighted that reducing a single completed block can change CUDA arithmetic ordering. In the mask, block c is eligible only for c ≤ b−4. The active column c = b is above that cutoff. Its zero value may differ from the stock mean, while its masked score must still match.

Each of [A](evidence/trace-2.json) and [B](evidence/trace-3.json) matched [stock](evidence/trace-1.json) across all 4,356 diagnostic layer visits. Live checks covered key history, queries, completed means, presence, masked scores, page allowance, ordered indices, bias, validity and pre-cast attention, including dtype, device, shape and bytes. The 12 per-layer digests also match the [WP-0071 stock pass](../WP-0071/evidence/trace-1.json). Fifteen [cutoff tests](evidence/cutoff.json) covered ties, changing allowance and fallback. The synthetic case with 17 tied eligible blocks remains separate from the single-page document.

All 12 requests completed. Each of the 11 dense requests reproduced the [same canonical output](../WP-0067/evidence/output-1.json), including 363 generated IDs, text, page layout, stop and witness. The excluded warm-up matched its own reference. The timed calls checked positions, cache history, restoration and final output without the diagnostic tensor copies. No OCR improvement was tested. The [known seal ID error](../../coordination/WP-0068/checks.md) remains.

## Page comparisons

Use paired differences A minus B, so a negative value favors A. Compute each difference and its fraction of A before taking medians. The clock includes rendering, cache setup, decode, cleanup and synchronized durable output. The interval from first choice through stop isolates the later part of each page, including other work between choices.

| Slots in time order | A page, s | B page, s | Page A−B, ms | After first choice A−B, ms |
| --- | ---: | ---: | ---: | ---: |
| 4 A, 5 B | 16.924 | 16.964 | −40.709 | −53.304 |
| 6 B, 7 A | 16.599 | 16.613 | −14.351 | −13.929 |
| 8 B, 9 A | 16.409 | 16.459 | −50.129 | −51.713 |
| 10 A, 11 B | 16.549 | 16.875 | −325.947 | −316.898 |

For example, pair 1 took 16,923.765 ms for A and 16,964.474 ms for B. B took longer on both clocks in every pair. The paired median reductions were −45.419 ms (−0.273%) and −52.508 ms (−0.321%), respectively. The separate overall page medians were 16.574 s for A and 16.744 s for B. Subtracting those medians loses the pairing. The [advance rule](README.md#live-checks-and-decision) required four wins on both clocks plus a median page saving above A's 514.853 ms range. All three conditions failed. No attempts were discarded.

## What happened at the updates?

For each method the [isolated replay](updates.py) used the same 156 saved stock key prefixes on the same device. One warm-up per method verified completed means at every update. Each measured sequence included engine creation, reduction, buffer growth and a final device drain. It excluded input transfers, subsequent checks and query scoring. After each sequence the worker checked the final completed columns and the work counts.

| Pair | A, ms | B, ms | A−B, ms |
| ---: | ---: | ---: | ---: |
| 1 | 42.939 | 42.609 | 0.330 |
| 2 | 43.922 | 46.771 | −2.848 |
| 3 | 43.273 | 43.415 | −0.142 |
| 4 | 43.715 | 44.532 | −0.817 |
| 5 | 42.984 | 43.265 | −0.281 |
| 6 | 44.228 | 42.628 | 1.600 |
| 7 | 42.927 | 42.488 | 0.439 |
| 8 | 42.424 | 43.119 | −0.694 |

B won three of eight. Its median paired reduction was −0.212 ms (−0.491%). The eight-win consistency requirement failed. The A replay median of 43.128 ms is about 0.26% of A's 16.574 s page median. This compares scale across two schedules. It cannot estimate the contribution of updates to the live page or bound the benefit of removing them. Unchanged dispatch frequency and added writes are plausible explanations. The experiment does not separate their costs.

**The page difference cannot be assigned to the update alone.** A post-hoc split groups the 363 consecutive host choice intervals by whether their position triggered a table refresh. Across the four pairs B minus A for the 13 refresh intervals totaled −15.218, −3.960, +0.287 and −7.909 ms per page. For the other 350 intervals B minus A totaled +68.522, +17.889, +51.426 and +324.807 ms. Thus most extra elapsed time appeared between refreshes. These intervals include other layers and asynchronous work. They cannot locate a kernel or establish causality. This split did not enter the decision.

## Disposition and smallest next comparison

The [independent outcome reviewer](../../agent-reports/eld-math-reviewer/WP-0072/002_2026-12-22_review_eld-math-reviewer.md) reproduced both negative decisions. The review identifies dispatch costs, 156 writes of new means, 24 buffer initialization events (one means tensor and one presence tensor per event), 12 growth copies and retained mask arithmetic as plausible costs. Their individual effects remain unmeasured. Update replay peaks are cumulative. For memory comparisons use the page receipts, which reset peaks on entry.

**Park the incremental path.** Its linear bound is useful for reasoning about much longer sequences. This page reached only 21 columns, with a single image page and no real page switch. No crossover length has been measured. The next useful test is to compare the WP-0071 full refresh with original stock across a short page, another dense page and a multipage document with actual page changes. Verify exact choices, eligibility, output and reset before balanced timings. If performance differs across documents, measure the remaining time between choices on those same inputs before picking the next optimization.

## Reproduce the readings

From the product root on CPython 3.12, run the following offline. The third check reproduces the exploratory split in milliseconds with positive values meaning extra time for B.

```sh
python3 -I -B docs/research/WP-0072/check.py
python3 -I -B docs/research/WP-0072/report.py
python3 -I -B - <<'PY'
import json
from pathlib import Path
root = Path("docs/research/WP-0072/evidence")
def windows(slot):
    trace = json.loads((root/f"trace-{slot}.json").read_bytes())
    edges = trace["choices"]
    updates = set(trace["layers"][0]["positions"])
    assert len(edges)==364 and len(updates)==13
    times = [(b[0]-a[0])/1e6 for a,b in zip(edges,edges[1:])]
    return [sum(t for i,t in enumerate(times) if ((279+i) in updates)==flag)
            for flag in (True,False)]
for a,b in ((4,5),(7,6),(9,8),(10,11)):
    full,append = windows(a),windows(b)
    print(a,b,[round(y-x,3) for x,y in zip(full,append)])
PY
```

Source `cb688915a805e26007b0abb760ec836e793fe108`, [single-use release](../../coordination/WP-0072/release.json) `067e82f3c7b21fa669b839a8cfe5dd9ef3f4ef31`, evidence `2ce7693d9ce1d151d00f74c62d3dfdef87476231`. Offline reconstruction checks receipt consistency and timing arithmetic. It cannot regenerate the discarded activation bytes. The [lease was returned](evidence/return.json). No production code, checkpoint or installed package changed. No further execution is released.
