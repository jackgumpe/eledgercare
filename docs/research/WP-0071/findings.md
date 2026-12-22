# Summary reuse shortened all four measured Linux page reads

**Does the earlier one-layer gain survive complete generation?** Yes, for this synthetic page in this resident Linux worker. Reuse reduced elapsed time by a median **1.403 seconds per pair**, or **7.49%** when measured as a fraction of each paired stock time. The smallest reduction was 0.181 seconds. Every checked output matched. A typical gain on other documents remains unknown.

[Method and proof](README.md) · [Full timing data](../../coordination/WP-0071/summary.json) · [Evidence](evidence/) · [Integrity inventory](../../coordination/WP-0071/checks.json)

## The change was when to compute a weighted mean

The router scores groups of 32 earlier keys. Each group has a learned weighted mean. Stock rebuilds the means at every position. The experiment kept one table per layer and rebuilt it at the start of each request and when the current block changed. At position p the current block is b = floor(p/32). Only blocks c ≤ b−4 can receive a remote score. Appending a key within b can change only the masked column b. The live query, score product, page filter, ordering, bias and attention must still run. This is the [same scoring equation evaluated on a different schedule](README.md#what-changes-mathematically).

For example, at positions 640 and 641, block 20 is current. In the [constructed check](evidence/cutoff.json), appending a key changed the first component of that column's weighted mean from 0 to 1. Keeping 0 internally still gave the exact masked scores. At 640 the router had to build a new table because block 16 had just become eligible. The check also forced 17 equal eligible scores competing for a 16-entry window and exercised page fallback. All 15 mask comparisons passed.

The [earlier fixed-vector test](../WP-0070/findings.md) cached the block numbers and ranks whenever their lengths repeated. It missed one comparison against fresh calculation. This page test rebuilt those vectors normally. Its only treatment was summary reuse, with separate lifetimes for each layer and each request.

## What matched

- **Two diagnostic requests** compared stock and reuse on positions 279…641. All 4,356 layer visits matched on the checked fields, including input history, earlier summaries, masked scores, page allowance, ordered indices, bias, validity and pre-cast attention. The [stock](evidence/trace-1.json) and [treated](evidence/trace-2.json) receipts have the same 12 per-layer digests. The live worker compared dtype, shape, device and actual bytes. It then discarded the private tensor data. An offline reader can check the receipts but cannot independently regenerate those bytes.
- **Each treated request** started empty. Each of 12 layers built on the first call at position 279 and at 288, 320, …, 640. That is 13 builds and 350 hits per layer, or 156 builds and 4,200 hits in place of 4,356 decode builds. The active column may be stale. The test explicitly excludes it from summary equality while requiring the entire masked score vector to match.
- **All 11 calls** matched the corresponding WP-0067 page record. The excluded warm-up used A.pdf. The other ten used dense/source.pdf and reproduced the same [363 generated IDs, text, layout, termination and monitored path](../WP-0067/evidence/output-1.json). The eight timed calls omitted the diagnostic tensor copies. They retained the stock witness and checked output bytes, position continuity, role counts and restoration of the original function. This preserves the [known seal ID error](../../coordination/WP-0068/checks.md). No accuracy improvement was tested.

## Paired timings

A is stock and B is reuse. Adjacent requests formed pairs in AB, BA, BA, AB order. The clock starts before rendering and ends after synchronized durable output. It includes cache setup and cleanup. The model was loaded once before these measurements. Diagnostic passes and warm-up are excluded. The interval after first choice ends with the stop choice.

| Slots in time order | Stock page, s | Reuse page, s | Saved, s | Saved, % | Saved after first choice, s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 A, 4 B | 18.396 | 17.112 | 1.283 | 6.98 | 1.284 |
| 5 B, 6 A | 19.024 | 17.502 | 1.522 | 8.00 | 1.516 |
| 7 B, 8 A | 17.979 | 17.798 | 0.181 | 1.01 | 0.151 |
| 9 A, 10 B | 18.066 | 16.523 | 1.543 | 8.54 | 1.540 |

Calculate differences before rounding. Within pair j, the saving is Dⱼ = Aⱼ − Bⱼ. For example, pair 1 saved 18.395834 − 17.112444 = 1.283390 seconds. The median of Dⱼ is 1.402702 seconds. Separately, the median of Dⱼ/Aⱼ is 7.4884%. The two unpaired page medians were 18.231 s and 17.307 s. Subtracting them loses the matching. The [rule fixed before launch](README.md#decision-rule-for-the-page) required every page and every after-first interval to improve plus a median paired page saving greater than the stock range, 19.024486 − 17.979141 = 1.045345 seconds. All conditions passed. No failed or slow row was removed.

The median paired saving after the first choice was **1.400 seconds** (7.59%). Time to first choice fell in three pairs and rose in one. Its median paired saving was 5.599 ms. The interval from stop to durable output grew by a median paired 1.126 ms. These medians cannot be added to reconstruct the median page difference. Peak Torch allocation and reservation were identical across the eight timed requests, 6,955.46 MiB and 7,134 MiB respectively. A common request peak can conceal smaller differences during decode. The worker also retained its allocator between calls.

### The third pair is a useful counterexample

Faster pages do not imply every part was faster. In a **post-hoc** split at choice 273, roughly three quarters through decoding, the treated call in pair 3 saved 474.339 ms over the first 273 intervals, then took 323.781 ms longer over the last 90. The last 90 intervals in the other pairs saved 360.925, 398.223 and 225.739 ms. The timestamps alone cannot distinguish scheduling drift from other causes. This split did not enter the decision. Treat the four pairs as repeated observations of one page in one process.

## Decision and smallest next test

[Opus](../../agent-reports/eld-owner-probe/WP-0071/001_2026-12-22_review_eld-owner-probe.md) checked that the private binding reaches decode while prefill still uses the original code. The [independent outcome reviewer](../../agent-reports/eld-math-reviewer/WP-0071/002_2026-12-22_review_eld-math-reviewer.md) reproduced the paired decision and highlighted two limits.

1. **Candidate coverage.** The table reached width 21, but the [recorded layout](evidence/output-1.json) and [page rule](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L482-L528) put all eligible image content in blocks 0…8 on one page. More than 16 eligible blocks competing for places occurred in the constructed check only. There was no live page switch.
2. **Memory.** At width 21 the FP32 means alone occupy 12 × 21 × 128 × 4 = 129,024 bytes (126 KiB) across the layers, plus presence masks and overhead. Identical measured peaks cannot establish zero added storage or identify the phase responsible for the peak.

**Advance summary reuse to a broader research check.** The smallest useful extension is to repeat matched stock and reuse requests on a short page, a different dense page and a multipage document with actual page transitions. Verify resets, candidate masks and full output parity before judging timing on each. Keep the forced cutoff test separate unless a real page actually presents more than 16 eligible blocks. A mismatch or a reversal on another workload would limit the recommendation. Production adoption remains open.

Do not extrapolate the [22.33% layer replay](../WP-0070/findings.md) to whole pages. That interval started with prepared projections, covered one layer and excluded the rest of decoding. This study measured the actual page in a research worker. The Python score implementation and its checks are part of its observed cost. Nothing here establishes how another implementation or a different document would perform.

## Reproduction and custody

Run these checks from the repository root on CPython 3.12 with no device. The last one reproduces the exploratory split in milliseconds.

```sh
python3 -I -B docs/research/WP-0071/check.py
python3 -I -B docs/research/WP-0071/report.py
python3 -I -B - <<'PY'
import json
from pathlib import Path
root = Path("docs/research/WP-0071/evidence")
def intervals(slot):
    t = json.loads((root/f"trace-{slot}.json").read_bytes())["choices"]
    return [(t[b][0]-t[a][0])/1e6 for a,b in ((0,273),(273,363))]
for stock,reuse in ((3,4),(6,5),(8,7),(9,10)):
    print(stock,reuse,[round(a-b,3) for a,b in zip(intervals(stock),intervals(reuse))])
PY
```

Source `0bfa4a020a512161616eb85f0bcbe8713c7e8f9e`, [single-use release](../../coordination/WP-0071/release.json) `4003b6bff231735014f4bb96348129bf04c77688`, evidence `f06d6df01fbc452ebf9ee14c2ba082381d631b3d`. The [lease was returned](evidence/return.json). The temporary change existed only inside treated requests in the isolated research worker. The checkpoint, installed code and production path remain unchanged. No further execution is released.
