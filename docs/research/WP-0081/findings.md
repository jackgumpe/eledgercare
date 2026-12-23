# Seven faster pairs, one two-second loss and an unresolved three-page result

**Keep native expert dispatch as the reference for the inspection window.** Using six IDs instead of 64 counts saved a median **176.398 ms (1.735%)** on the eight paired requests. One loss of **1,952.817 ms** during a 12.184 s request erased the net saving. Across all eight, B took 83.123 s against A's 82.794 s, a total of **329.131 ms longer**. Neither direction passed the prespecified test. This limits how far the one-page result travels.

The loss was concentrated in **64 generation steps on page two**. The same part of the document was much faster on every other call, including the other seven using six IDs. All outputs and diagnostic comparisons passed. We can locate the delay in the recorded timeline. Its cause remains open.

## What was compared

The [one-page result](../WP-0080/findings.md) justified repeating one narrow change. During single-token decoding, A looks up active experts using 64 counts. B reads the six distinct IDs already selected and sorts them on the host. Both use native multi-row prefill, device packing, expert kernels, inverse placement, combination order and the shared result. Both also use the same full-refresh summaries and ordered Entmax. This estimates the additional value of six-ID dispatch given those two changes. The [proof and counterexamples](../WP-0079/proposal.md#what-can-a-single-token-route-preserve) explain why the shortcut is restricted to one row and distinct selections.

One resident Linux worker received a stock warm-up, constructed cases, two diagnostic inspection windows and an excluded warm inspection in each arm before the 16 timed requests. The [protocol](README.md) charges rendering, setup, generation, restoration, durable output and drain. Both arms retain the same choice timestamps without internal diagnostic probes in timed slots. There were no retries.

## What the three-page case tests

The [synthetic inspection](../../coordination/WP-0081/rasters.json) starts with 827 tokens and emits 210 before stop. The one-page materials order started with 279 and emitted 222. The inspection has a longer prompt and a shorter generation. Its page count, content, mask changes and n-gram window also differ. A comparison across these two experiments cannot isolate the effect of prompt length.

The [A diagnostic](evidence/trace-1.json) and [B diagnostic](evidence/trace-2.json) agreed on 2,310 single-row schedules, 13,860 routed expert calls, 2,310 shared results and 2,520 attention visits per arm. The [expert comparison](../WP-0080/probe.py) checked packing, order, tensor bytes and placement. The [worker](page_worker.py#L68-L71) checked host reads in **both** excluded diagnostics G and H, then ran without those probes on the clocked pairs. Each arm made 2,310 logical scheduling reads in the diagnostics with zero observed scalar reads in the guarded code. The total payload fell from 1,182,720 to 110,880 bytes. Both still block once per visit. No physical transfer or wait cost follows from these counts.

The [page test](../WP-0077/comparison.py) checked the live allowance on each diagnostic visit. At positions 898 and 1,036 it changed from blocks 0–8 to 8–17 and then 17–25 while the latest summary builds were at 896 and 1,024. Each layer built eight times and reused 202 times. All 20 inspection outputs matched the [archived stock bytes](../WP-0074/evidence/output-5.json), including the blank third page, token sequence, parsed links and stop. Equality also preserves a known error. The [printed route](../../evaluation/WP-0015/dev/boundary/truth.json#L9) is `MR-I1O`. Stock and both versions read `MR-I10`.

## All eight pairs

Each saving equals A minus B. A positive sign favors the six IDs. Percentages divide by each pair's A duration. The final three columns partition the same elapsed saving before rounding, using the [retained clocks](../../coordination/WP-0081/summary.json).

| Pair | Order | A, ms | B, ms | Saving, ms | Saving % | Before first choice, ms | First choice to stop, ms | After stop, ms |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 10032.715 | 9784.886 | +247.829 | +2.470% | +0.912 | +248.014 | -1.097 |
| 2 | BA | 10070.715 | 10038.858 | +31.857 | +0.316% | -2.145 | +34.583 | -0.581 |
| 3 | BA | 10161.949 | 9955.692 | +206.257 | +2.030% | +10.276 | +197.209 | -1.228 |
| 4 | AB | 10231.129 | 12183.946 | -1952.817 | -19.087% | +11.052 | -1963.740 | -0.129 |
| 5 | AB | 11449.919 | 10795.289 | +654.630 | +5.717% | -30.728 | +686.425 | -1.067 |
| 6 | BA | 10395.295 | 10156.300 | +238.996 | +2.299% | -10.628 | +249.257 | +0.367 |
| 7 | BA | 10284.682 | 10187.103 | +97.579 | +0.949% | +6.024 | +91.595 | -0.041 |
| 8 | AB | 10167.661 | 10021.122 | +146.539 | +1.441% | +3.211 | +143.856 | -0.529 |

## Why the result stays open

B won three AB pairs and four BA pairs. The four adjacent opposite-order means were **+139.843, −873.280, +446.813 and +122.059 ms**. This fails the condition that all four be positive. The median block saving was 130.951 ms. The median absolute deviation of block means was 162.377 ms and the median absolute order half-difference was 157.902 ms. The [required margin](README.md#gates-and-measurements) was twice the larger, or 324.754 ms. The reverse test fails too.

The median decode block saving was +129.512 ms. This corroborates the more frequent direction but cannot overrule the complete-request test. Across all eight pairs, B spent 12.027 ms more before the first choice, 312.800 ms more from first choice through stop and 4.304 ms more after stop. The median paired percentage describes the middle of the pairs. Total time also charges the full cost of a single large loss. Both matter for long documents.

The [independent reconstruction](../../agent-reports/eld-math-reviewer/WP-0081/003_2026-12-23_review_eld-math-reviewer.md) also checked the sensitivity of the margin. Temporarily setting aside the second block leaves a median of 139.843 ms. Twice the median absolute order half-difference is still 215.972 ms. The remaining pairs also show order variation. This is a descriptive check only. All eight pairs count in the decision.

## Where pair four lost time

These are descriptive checks of the common choice clocks, separate from the decision rule. For the zero-based choice index $j$, the interval from choice $j$ to $j+1$ includes processing the token chosen at $j$. Page markers at 0, 71 and 209 divide the 210 intervals. Index 210 is stop. The intervals sum to the measured decode time. They include all work between choices.

| Emitted indices, inclusive | [A, slot 11](evidence/trace-11.json), ms | [B, slot 12](evidence/trace-12.json), ms | A minus B, ms |
| --- | ---: | ---: | ---: |
| 0–70, first page | 3,330.029 | 3,261.172 | +68.857 |
| 71–208, second page | 6,261.036 | 8,293.054 | −2,032.018 |
| 209, blank page marker to stop | 44.904 | 45.483 | −0.579 |

Within page two, positions 928–991 span two complete 32-token blocks, indices 101–164. B took 4,699.056 ms there against 2,909.690 ms for A. The **1,789.366 ms gap accounts for 91.1% of the decode loss**. B's other seven times for those same positions ranged from 2,785.116 to 3,210.511 ms. Neither page switch occurs in those blocks. A fixed cost at a page transition alone would fail to explain the pattern.

The delay was spread across many choices. Using 60 ms as a descriptive threshold after inspection, 32 intervals in B's slot 12 exceeded it, 30 inside the two blocks. The largest took 232.702 ms. The immediately following [A in slot 13](evidence/trace-13.json) also had 13 intervals over 60 ms. The other 14 timed requests had none. No observation has been removed.

The [worker thread clock](evidence/time-12.json) accumulated 12.124 s of user and system CPU time around the 12.184 s request. That leaves little room for a two-second period entirely off CPU. A busy wait can still accumulate CPU time. The [supervisor observations](evidence/observations.json) show the same 7,418 MiB worker allocation around this episode, while free device memory changed from 7,569 to 7,830 MiB. The sampling interval there was also the longest in the series, 2.155 s. Free disk rose 14.6 MiB in the following interval. These observations are compatible with a changing system load. They cannot establish its cause, price the blocking read, or distinguish a device wait from extra work in the worker. The evidence does not establish a dispatch regression or justify discarding pair four.

## Next decision

Keep the [one-page result](../WP-0080/findings.md) scoped to the materials order. The smallest follow-up for dispatch would reverse the arm order in a fresh, independently reviewed series on the same window. Pin the 928–991 interval, its neighbors and the full request before observing timings. A repeated B-specific penalty at these positions would warrant a focused dispatch trace. A shift in time that also affects A would motivate measuring shared waits and system conditions. Failure to reproduce the episode would leave its cause unresolved. Do not automatically promote a history change on this result. The [history question](../WP-0079/findings.md#when-to-move-history-ahead) still needs evidence on growing prefixes.

**After priority five is decided, even if the CPU helper is dropped**, run the [scale evaluation](scale-checkpoint.md) under its own reviewed protocol. Compare the retained combination against unmodified Linux and remove one independent change at a time. Give full-document elapsed time and failures the same visibility as the typical paired saving. Include denser output, larger rasters and their intersection, plus 12- and 48-page documents. Distinguish a sequence of three-page calls with resets from one uninterrupted context. A larger continuous call needs separate qualification. These are proposed targets. This packet ends with the three-page evidence.

## Reconstruct offline

From the product root on CPython 3.12, the following checks verify the [evidence inventory](../../coordination/WP-0081/checks.json) and reconstruct the frozen decision. The last snippet uses the recorded timestamps to reproduce the additional page and block checks. It does not execute OCR.

```sh
python3 -I -B docs/research/WP-0081/check.py
python3 -I -B docs/research/WP-0081/report.py | cmp - docs/coordination/WP-0081/summary.json
```

```python
from pathlib import Path
from itertools import pairwise
import json

folder = Path("docs/research/WP-0081/evidence")
def read(name):
    return json.loads((folder / (name+".json")).read_bytes())
def elapsed(i):
    edges = read(f"trace-{i}")["choices"]
    return [b[0]-a[0] for a,b in pairwise(edges)]
t = {i:elapsed(i) for i in range(5,21)}
pairs = [(i,i+1) if read(f"trace-{i}")["arm"]=="A" else (i+1,i)
         for i in range(5,21,2)]
for lo,hi in [(0,71), (71,209), (209,210), (101,165)]:
    def dur(i):
        return sum(t[i][lo:hi])/1e6
    savings = [dur(a)-dur(b) for a,b in pairs]
    print(lo, hi, dur(11), dur(12), savings)
for i in t:
    print(i, sum(x>60_000_000 for x in t[i]), max(t[i])/1e6)
```
