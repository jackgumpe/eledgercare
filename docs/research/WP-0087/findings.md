# What moved the Linux decode clock?

**Keep the current monitoring for comparisons.** Dropping optional per-layer checks saved time in all eight pairs. Adding detailed tracing cost time in all eight. Both effects fell inside the variation measured by identical repeats. We have evidence of direction on this workload and too much uncertainty to quote either effect as a repeatable performance change.

The strongest clue about the earlier 48-page drift is how widely it spread. The same configuration got faster at **6,085 of 6,105 token positions** when we compared early and late group medians. The cause remains open.

[Protocol](README.md) · [Every pair and host interval](measurements.md) · [Frozen summary](../../coordination/WP-0087/summary.json) · [Independent replay](../../agent-reports/eld-math-reviewer/WP-0087/003_2026-12-24_review_eld-math-reviewer.md)

## How large were the differences?

One resident Linux worker repeated the same three pages, 25–27 of the [delivery register](../WP-0086/findings.md), using summary reuse and ordered Entmax throughout. F is the ordinary measurement used for the earlier comparison. Every row has eight separate adjacent pairs, four in each order. Positive values mean the alternative finished sooner. Calculate the difference and percentage within each pair, then take medians.

| Alternative to F | Faster pairs | Paired median | Paired % | Median with F first | Median with F second | Balanced estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F, identical repeat | 4/8 | −56.5 ms | −0.52% | −66.1 ms | −12.7 ms | −39.4 ms |
| N, remove the input and choice clocks | 5/8 | +11.8 ms | +0.11% | +46.6 ms | −1.0 ms | +28.1 ms |
| L, lighter layer monitoring | 8/8 | +215.1 ms | +1.98% | +180.1 ms | +241.3 ms | +212.0 ms |
| D, detailed host timestamps | 0/8 | −315.7 ms | −2.86% | −327.8 ms | −315.7 ms | −318.0 ms |

The [balanced estimate](README.md#can-a-difference-survive-the-controls) is the median of four block means, each combining opposite orders. Both L and D passed the original order and consistency checks. They missed the additional **347.5 ms** repeat threshold proposed by [Astra](../../agent-reports/eld-rd-carbon/WP-0087/001_2026-12-24_research_eld-rd-carbon.md) and frozen before measurement. In rounds seven and eight the absolute gaps between identical runs were 566.4 and 128.6 ms. Their mean set that threshold. The median absolute repeat gap across all rounds was smaller, 149.6 ms. Picking that smaller figure afterward would change the interpretation. Keep the original rule. A failure to distinguish the effect leaves open how much it costs.

The endpoints include rendering through synchronized output publication. L saved a median 210.0 ms between first choice and stop. Median saving after stop was 6.9 ms including 6.8 ms in the interval containing raw publication, parsing and deferred checks. These are separate medians. The timing difference was already visible during generation. A faster final check alone cannot explain it. D added a median 307.7 ms during decode. The corresponding balanced estimates, +207.2 and −312.7 ms, also fell short of the 358.8 ms decode repeat threshold. N has no choice clock and supports only an elapsed comparison.

[Opus](../../agent-reports/eld-owner-probe/WP-0087/002_2026-12-24_review_eld-owner-probe.md) pointed out that D writes its trace after the endpoint. The next call could still be affected. The D difference had the same sign in both orders, including when F followed D. This leaves possible carryover and does not identify its magnitude.

## Were a few pauses responsible for the earlier drift?

The earlier 24 B documents used identical code, inputs and outputs, with 16 calls and 6,105 emitted IDs per document. Within each document sum first-choice-to-stop durations and divide by 6,105. Take medians across each chronological set of eight documents. The thread counter sums user and system time from the issuing thread across the same 16 calls. It includes the initial synchronization and omits the gaps between calls.

| Chronological group | Whole document | Decode ms per ID | Pages 25–27 ms per ID | Summed issuing-thread time |
| --- | ---: | ---: | ---: | ---: |
| Against stock | 312.437 s | 49.311 | 49.344 | 310.770 s |
| Against reuse alone | 299.310 s | 47.140 | 47.261 | 297.721 s |
| Against ordering alone | 289.283 s | 45.493 | 45.414 | 287.315 s |

As a descriptive check after the run, align each interval by window and emitted token offset. All early and late token sequences matched. Subtract the median of eight late interval lengths from the median of eight early lengths at each position. The median difference over positions was **3.214 ms**. The early interval was longer at 6,085 positions (99.67%), including 2,863 of 2,878 in the dense request and all 210 in this control. These are correlated positions from the same documents. They supply no additional independent trials. This broad shift is inconsistent with a few isolated slow tokens accounting for the whole trend.

The largest new identical-pair decode gap also spread over many positions. Slot 54 took 570.3 ms more than slot 53 during decode, with a longer interval at 148 of 210 positions. The largest single positive difference was 17.0 ms. The issuing thread accumulated 537.0 ms more CPU time over the wider call. Time spent off CPU alone is a poor explanation.

Across the 40 measured F calls, median elapsed time was 10.998 s and median decode cost was 49.609 ms per ID. The first 20 and last 20 gave 49.458 and 49.942 ms per ID. The short series did not reproduce the earlier downward trend. The thread CPU to elapsed ratio had a median of 99.78%. Active waiting, driver work and Python execution all count. In 210 in-call samples, the worker appeared on ten logical CPUs, with more than one observed in 39 of 40 F calls. Sampled CPU frequency ranged from 3.991 to 4.145 GHz and the GPU SM clock from 2,602 to 2,962 MHz. These sparse observations identify neither a cause nor a controlled clock rate. The older series lacks matching clock and placement samples. Its comparator changed with time.

## Where does time recur?

Across eight measured D calls, 1,680 intervals and 677,040 internal timestamps accounted for **86.202 seconds** of decode exactly. The table groups time by the Python operation that starts each span. The averages divide pooled time by 1,680. The residual contains transitions, output projections and other work outside the named spans.

| Host span | Visits per ID | Mean ms per ID | Share of D decode |
| --- | ---: | ---: | ---: |
| Attention input, projections and main rotation | 12 | 6.564 | 12.79% |
| Individually routed expert calls | 66 | 5.832 | 11.37% |
| Index projections and normalization | 12 | 4.569 | 8.90% |
| Ordered Entmax | 12 | 4.246 | 8.28% |
| Block scoring with reuse | 12 | 3.341 | 6.51% |
| Attention mask construction | 12 | 3.002 | 5.85% |
| Unclassified transitions and residual work | 24 | 4.819 | 9.39% |

Attention input led the named groups on all eight calls. Its smallest lead over expert calls was **126.9 ms per call**. This missed both the decode repeat threshold and the largest absolute D versus F shift of **719.8 ms**. It fails even the repeat test alone. A broad input span includes several operations while each expert span covers a single invocation. Finer boundaries could change the ranking. Host spans include callbacks, launches and waits for previously queued work. The measurements establish neither a dominant GPU kernel nor a removable amount of time.

[Neon](../../agent-reports/eld-math-reviewer/WP-0087/003_2026-12-24_review_eld-math-reviewer.md) requested a sensitivity check for unequal callback counts. Each D call has 2,520 input marks, 13,860 expert marks and 16,170 dispatch marks. As an illustration, spread the balanced 312.749 ms decode difference equally over 84,630 extra marks. This assigns 3.695 microseconds to each. Subtracting those hypothetical costs increases the smallest input lead by (13,860−2,520) × 3.695 microseconds, or about 41.9 ms. The adjusted 168.9 ms still misses both thresholds. Conversely, charging 50.4 extra microseconds to each input visit alone would erase the smallest lead. The test measured neither allocation. We apply no correction.

## Decision

Adopt Neon's independent disposition at `bf49e44104592a93d499451eaa4f5ec839fdbad4`. Accept the measurements and withhold causal attribution. We narrow two interpretations in the review. The reported 2,947–2,962 MHz range describes the round medians for F. Individual samples varied more. The short study changed only optional instrumentation. Its observed differences were small compared with a full decode interval, but an interaction between observation and the multi-hour conditions remains possible. Keep both previously validated research changes, all guards and ordinary F monitoring. Do not deduct a fixed overhead from earlier results.

**Does moving the issuing thread among logical CPUs contribute to the large repeat gaps?** Neon suggested testing placement and recording context switches, garbage collection and a pair of device events. Start with the same F/F calls in both conditions. Compare default placement with restricting only the issuing thread to one allowed logical CPU for the life of a separate test. Keep hardware clocks, model, process limits and guards unchanged. Alternate condition order. Use equal numbers of repeat blocks and the same counters on both sides. Record changes in median time as well as repeat spread. If placement matters, preventing migration should consistently shrink the gaps. If comparable jumps remain on a fixed CPU, migration is insufficient to explain them. A device event interval can include idle time between launches. It would still require separate evidence to identify kernel cost. This recommendation carries no execution release.

## Scope and replay

All **69 calls** completed. One unmodified warm call and four calibration calls were excluded from timing. All 68 three-page returns matched the [stock record](../WP-0086/evidence/output-9.json) on the 210 emitted IDs, natural stop, raw response, parsed text, page order and common checks. The nine L calls omitted six fields by design. The other 59 retained the full witness. Each of the 12 layers built summaries at positions 827, 832, 864, 896, 928, 960, 992 and 1,024 with 202 hits. No changes to the math, original worker or production code. These 68 repetitions use one deliberately selected window. They imply no new quality or long-context claim.

[Source](README.md) `6b809c83f58bbc13267c8c4bfbb30e53dd646f99` · [release](../../coordination/WP-0087/release.json) `acdbc8cd1a1b53edba8d809b77af733b000af7e8` · [422-file inventory](../../coordination/WP-0087/checks.json) at `5ce45d6445e99b609cb13931f2a41f3c36ddb1a7` · [GPU returned](evidence/return.json).

Run from the repository root on CPython 3.12. The first commands reproduce the frozen primary checks and results. The last block reproduces the chair's additional descriptive comparison, which has no role in the primary decisions. It prints the position count, positive differences, median, maximum and sum of signed differences in ms. A sum of position medians differs from a median of document totals.

```bash
python3 -I -B docs/research/WP-0087/check.py
python3 -I -B docs/research/WP-0087/report.py | cmp - docs/coordination/WP-0087/summary.json
python3 -I -B - <<'PY'
from pathlib import Path
from statistics import median
import json
def gaps(packet,i):
    root = Path(f"docs/research/WP-{packet:04}/evidence")
    q = json.loads((root/f"trace-{i}.json").read_bytes())["choices"]
    return [b[0]-a[0] for a,b in zip(q,q[1:])]

def shifts(x,y):
    ds = [a-b for a,b in zip(x,y,strict=True)]
    print(len(ds),sum(d>0 for d in ds),median(ds)/1e6,max(ds)/1e6,sum(ds)/1e6)

def typical(documents):
    result = []
    for k in range(1,17):
        groups = [gaps(86,16*j+k) for j in documents]
        result.extend(median(p) for p in zip(*groups,strict=True))
    return result

early = (1,2,4,7,9,10,12,15)
shifts(typical(early),typical([j+32 for j in early]))
shifts(gaps(87,54),gaps(87,53))
PY
```
