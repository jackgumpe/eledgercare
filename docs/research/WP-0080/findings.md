# Using the six selected expert IDs saved 120 ms on the materials order

**Keep the six-ID schedule as a Linux research candidate.** The materials order finished sooner in seven of eight adjacent pairs. The median paired saving was **120.210 ms (1.204%)** on requests taking about ten seconds. All four block means were positive and the result cleared the prespecified margin. Every one of the 20 order requests reproduced the archived result exactly.

The clearest timing difference appeared during decoding. The only losing pair also lost time there. One page in one process provides no general speed estimate, and an exact match retains existing OCR errors.

## What changed

[Native A](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L750-L824) discovers the active experts by making and scanning 64 counts. [B](dispatch.py) reads the six selected IDs once and sorts them on the host. For a single row and six distinct IDs each nonempty count is one. The two paths issue the same packed rows in ascending ID order, restore the same gate slots and perform the same weighted sum and shared branch. They both retain the original device sort, gather and blocking read. See the [protocol](README.md) and [counterexamples](../WP-0079/proposal.md#what-can-a-single-token-route-preserve) for the limits of this identity.

The [plan](../../coordination/WP-0080/plan.md) fixed full-refresh summaries and ordered Entmax in both arms. One resident worker ran a stock warm-up, constructed guard tests, two excluded diagnostics and an excluded order in each arm. The 16 timed orders followed in AB, BA, BA, AB order twice. Each timed request includes rendering, wrapper installation, guards, transfers, the B host sort where applicable, inference, cleanup, durable output writes and the final device drain. The only timing inside generation came from the common token-choice clocks.

## What matched

The [control diagnostic](evidence/trace-1.json) and [six-ID diagnostic](evidence/trace-2.json) compared the following on the same 279-token prompt and 222 emitted IDs.

| Check per arm | Observation |
| --- | --- |
| Expert schedules | 2,442 across 11 mixture layers, with identical IDs, gate weights, permutation, packed rows and call order |
| Routed expert calls | 14,652 matching inputs and outputs, including input strides and offsets |
| Restored outputs, shared branch and final sums | All 2,442 matched |
| Schedule reads inside dispatch | 2,442 explicit host reads, no observed scalar reads in either diagnostic |
| Logical scheduling payload | 1,250,304 bytes for A and 117,216 for B |
| Attention and routing | 2,664 matching visits, including key extensions, summaries, masks, selections, thresholds, weights and attention |
| Cache lifetime | Each layer built eight times and reused the result 214 times per order. State was cleared after the request. |

The [read check](probe.py) counts explicit tensor calls in Python. At eight bytes per entry, A reads 512 bytes and B reads 48 per visit. That is a 90.625% reduction in the schedule payload alone. Each arm still waits at the same point. The check cannot price the wait or measure physical bus traffic. The timed path uses the same code without diagnostic probes. Raw tensor comparisons were transient. Their per-layer hashes remain in the traces.

The [output reference](../WP-0074/evidence/output-3.json) covers every token, text, parsed result, termination, raster linkage and the existing guard witness. The warm-up used a separate reference. No slot failed, abstained, timed out or required a retry.

## Timing by pair and by phase

Positive savings favor B. All rows use the [same recorded clocks](../../coordination/WP-0080/summary.json). Each pair's percentage is its saving divided by its A duration.

| Pair | Order | A, ms | B, ms | Saving, ms | Paired % | Before choice, ms | Decode, ms | After stop, ms |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 10049.865 | 9833.950 | +215.915 | +2.148% | +1.584 | +213.714 | +0.617 |
| 2 | BA | 9940.446 | 9865.656 | +74.790 | +0.752% | -0.816 | +75.518 | +0.088 |
| 3 | BA | 9978.026 | 9868.155 | +109.871 | +1.101% | +5.763 | +103.529 | +0.579 |
| 4 | AB | 9990.748 | 9849.173 | +141.575 | +1.417% | +1.377 | +139.070 | +1.128 |
| 5 | AB | 9965.004 | 9851.805 | +113.199 | +1.136% | +6.957 | +106.766 | -0.524 |
| 6 | BA | 10042.671 | 10064.833 | -22.161 | -0.221% | +13.159 | -35.492 | +0.171 |
| 7 | BA | 9993.736 | 9866.515 | +127.222 | +1.273% | -0.893 | +128.376 | -0.262 |
| 8 | AB | 10001.444 | 9797.101 | +204.342 | +2.043% | +1.474 | +201.376 | +1.492 |
| Median |  | 9992.242 | 9858.731 | +120.210 | +1.204% | +1.529 | +117.571 | +0.375 |
| Total |  | 79961.941 | 78997.188 | +964.753 | +1.207% | +28.605 | +932.858 | +3.290 |

Exact phase differences sum to each paired saving. Displayed values round independently. The percentage in the median row is the median of paired percentages. The total percentage uses total A time as its denominator.

| Block | AB, ms | BA, ms | Mean, ms | Half difference, ms | Decode mean, ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | +215.915 | +74.790 | +145.353 | +70.562 | +144.616 |
| 2 | +141.575 | +109.871 | +125.723 | +15.852 | +121.300 |
| 3 | +113.199 | -22.161 | +45.519 | +67.680 | +35.637 |
| 4 | +204.342 | +127.222 | +165.782 | +38.560 | +164.876 |

### Did the result clear the rule?

Yes. A ran first in four pairs and B won all four. B ran first in four and won three. Median savings were 172.959 ms and 92.331 ms in those orders. The saving was larger with A first in all four blocks. This pattern warrants caution about order effects.

For each two-pair block, let $x$ be the AB saving and $y$ the BA saving. The mean $q=(x+y)/2$ cancels constant linear drift across slots. The half difference $r=(x-y)/2$ measures order sensitivity. In block 3, for example, $(113.199-22.161)/2$ gives about 45.519 ms. The median of all four means was $m=135.538$ ms, their median absolute deviation was $V=20.029$ ms and the median of $|r|$ was $O=53.120$ ms. The required threshold $2\max(V,O)$ was 106.240 ms. The margin was 29.297 ms using unrounded values.

This passed the [eight-pair rule](README.md#gates-and-measurements) at its minimum win count. The reversed slowdown rule failed. The median block saving from first choice through stop was positive at 132.958 ms. This corroborates the direction. It does not identify which operation saved the time. The paired median of 120.210 ms and the median block mean answer different questions. The decision uses the latter.

### Where did the time move?

Across the eight pairs, the complete requests saved 964.753 ms in total. Of that difference, 932.858 ms (96.7%) accrued between the first choice and the stop decision. The interval preceding first choice saved 28.605 ms and the tail saved 3.290 ms in aggregate. Those are differences of sums. They cannot isolate the count construction, scan, host sort or synchronization.

[Pair 6 ran B first](evidence/trace-15.json), then [A](evidence/trace-16.json). B lost 35.492 ms in decode. The other two phases recovered 13.330 ms, leaving B 22.161 ms slower overall. The two intervals outside decode offset part of the loss.

### How dependent is the finding on one block?

Two additional checks use the saved timestamps. They are descriptive and do not change the release rule.

* In the losing pair, B was faster on 108 of 222 matched intervals between choices. In each winning pair it was faster on 150 to 186. The worst single interval in pair 6 cost 9.413 ms at position 444. Even excluding it would leave a decode loss of 26.079 ms. No single long interval explains the reversal. These intervals share a request and cannot be counted as independent trials.
* Omitting each block in turn leaves a positive median block saving every time. The recalculated margin passes in three of the four subsets. With block 4 omitted the median is 125.723 ms against a 135.360 ms hurdle. A six-pair subset cannot replace the full test. This sensitivity and the larger AB savings limit how confidently the observed size can be carried to other runs.

<details>
<summary>Reconstruct the phase differences, matched intervals and margin sensitivity from the repository root with CPython 3.12</summary>

```python
from pathlib import Path
from statistics import median
from fractions import Fraction as F
import json
data = Path("docs/research/WP-0080/evidence")
summary = json.loads(Path("docs/coordination/WP-0080/summary.json").read_bytes())
def read(kind,i):
    return json.loads((data/f"{kind}-{i}.json").read_bytes())
def phases(i):
    t = read("time",i)["phase_ns"]
    edges = [x[0] for x in read("trace",i)["choices"]]
    assert len(edges)==223
    diffs = [b-a for a,b in zip(edges,edges[1:])]
    assert min(diffs)>0
    refresh = [j for j in range(222) if j==0 or (279+j)%32==0]
    assert len(refresh)==8
    refresh_ns = sum(diffs[j] for j in refresh)
    return [t[4]-t[0],edges[0]-t[0],edges[-1]-edges[0],t[4]-edges[-1],
            refresh_ns,sum(diffs)-refresh_ns, t[1]-t[0],edges[0]-t[1]]
def block(a,b):
    return F(a+b,2)
rows = []
for j,order in enumerate(["AB","BA","BA","AB"]*2):
    i = 5+2*j
    a,b = (i,i+1) if order=="AB" else (i+1,i)
    assert read("trace",a)["arm"]=="A" and read("trace",b)["arm"]=="B"
    row = [x-y for x,y in zip(phases(a),phases(b))]
    assert row[0]==sum(row[1:4])==summary["request"]["pairs"][j]["d"]
    assert row[2]==sum(row[4:6]) and row[1]==sum(row[6:])
    rows.append(row)
for name,ds in zip(["total","before","decode","after","refresh","hit","render/setup","prefill to first"],zip(*rows)):
    means=[block(x,y) for x,y in zip(ds[::2],ds[1::2])]
    print(name,"wins",sum(d>0 for d in ds),"median",median(ds),"sum",sum(ds),"block median",median(means))
d = [r[0] for r in rows]
q = [block(x,y) for x,y in zip(d[::2],d[1::2])]
h = [abs(block(x,-y)) for x,y in zip(d[::2],d[1::2])]
for omit in range(-1,4):
    keep = [z for i,z in enumerate(q) if i!=omit]
    m = median(keep)
    v = median(abs(z-m) for z in keep)
    o = median(z for i,z in enumerate(h) if i!=omit)
    print("omitted block",omit+1,"center",m,"hurdle",2*max(v,o))
    if omit<0:
        assert [m,v,o]==[summary["request"][k] for k in ("m","V","O")]
d = Path("docs/research/WP-0080/evidence")
def times(slot):
    edges = [row[0] for row in json.loads((d/f"trace-{slot}.json").read_bytes())["choices"]]
    return [b-a for a,b in zip(edges,edges[1:])]
def delta(i,j):
    return [x-y for x,y in zip(times(i),times(j),strict=True)]
for n,order in enumerate(("AB","BA","BA","AB")*2):
    a,b = 5+2*n,6+2*n
    if order=="BA":
        a,b=b,a
    ds=delta(a,b)
    at=ds.index(min(ds))
    print(n+1, a,b, sum(x>0 for x in ds), median(ds), sum(ds), 279+at, min(ds), sum(ds)-min(ds))
    if n==5:
        print("A and B", [times(k)[at] for k in (a,b)])

```

The first omission row, numbered zero, uses all four blocks. Each final row gives pair number, A slot, B slot, faster B intervals, median and total interval saving in ns, position of the worst difference, that difference and the sum of the others. The extra line gives both durations at position 444.
</details>

## Reproduction and review

[Opus](../../agent-reports/eld-owner-probe/WP-0080/002_2026-12-22_review_eld-owner-probe.md) admitted the frozen source `f5359e49639df3d4327c49295c61e5a3cc4d78bd` for one supervised run. The [release](../../coordination/WP-0080/release.json) at `71024c8eea0314179ed12273cfe6663bdb0d7e01` binds the input, environment and schedule. The [worker returned the GPU](evidence/return.json) and the before and after checks matched. [Neon](../../agent-reports/eld-math-reviewer/WP-0080/003_2026-12-22_review_eld-math-reviewer.md) independently reconstructed the result and accepted it and the offline correction.

The first standalone offline report loaded the earlier experiment's series module and stopped at import. [The correction](report.py#L8-L12) in `b7af6a5a0efc08a23def7ad275704c99a8521b32` changes only the offline import order and explains it. The original analysis with the local series loaded first and the repaired standalone report produced byte-identical summaries. The worker, timer, decision rule and records stayed fixed. No new OCR call was needed.

From the repository root at [evidence](../../coordination/WP-0080/checks.json) revision `741b988c539c4441d9249275f7b1e24904ef4901` or this closeout, run the following with CPython 3.12.

```sh
python3 -I -B docs/research/WP-0080/check.py
python3 -I -B docs/research/WP-0080/report.py | cmp - docs/coordination/WP-0080/summary.json
```

## What to test next

Repeat just this comparison on the [three-page inspection window](../WP-0074/findings.md#did-the-page-mask-follow-the-document). Its 827-token prompt is almost three times as long as the order's 279, while it emits 210 IDs against the order's 222. That gives a similar number of dispatch decisions with considerably more history. It is a useful replication under a changed workload. Content and page boundaries change too, so a different outcome would not establish a length threshold.

Keep the same timing and parity requirements, including live page masks at page transitions. A valid miss would limit the evidence for generalization. Check where the time moves before choosing another mechanism. Keep application behavior unchanged. No follow-up run is released here.
