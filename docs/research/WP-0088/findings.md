# Does the CPU keep the GPU waiting during Linux OCR?

**The strongest lead is the time between submissions.** In eight traced steps we matched 24,548 kernels to their CPU calls. For 326.2 ms of the 553.6 ms observed window, a recorded operation had finished and the next runtime call to issue work had yet to begin. This is a reason to investigate how quickly the CPU supplies work. The recorder itself coincided with a 49.8% longer window. We cannot transfer the observed percentage to normal decoding.

**None of the CPU placements won reliably.** Even with zero migrations on CPU 1, four requests were faster and four were slower than unrestricted placement. Keep the default scheduling policy. Keep adaptive scheduling third until there is a demonstrated difference a policy could exploit.

**Primary result withheld.** The 80 calls and all output checks succeeded. My original offline check assumed the same number of uploads on both documents. It failed. The [separate reconstruction](replay.md) accounts for every host transfer on both traces using the actual page guard. These results are retrospective. No threshold, primary record or live code was changed. [Frozen protocol](README.md) · [Individual measurements](measurements.md) · [Original failure](../../coordination/WP-0088/primary-status.json) · [Supplement](../../coordination/WP-0088/supplement.json)

## Where synchronization showed up

All 64 placement calls generated the same 210 IDs after an 827-ID prompt from the same three pages. There are eleven expert-count reads and one greedy token selection in each interval between choices. The 64 requests spent **6.482 s of 638.693 s** of decode in these brackets. The count reads accounted for 0.740% and greedy selection for 0.275%. Each bracket contains host work as well as possible waiting. A small local fraction leaves open the cost of a dependency that prevents earlier submission elsewhere.

We used two complementary measurements.

1. In four extra calls the current stream reported ready at **9,180 of 9,240** expert-count probes (99.35%). Every call exceeded 99%. Probe delay gives the stream time to catch up. These probes do not time a wait. Query versus neighboring control changed decode by −18.2, −87.8, −7.0 and +36.0 ms.
2. A single [activity trace](evidence/trace-79.json) measured the same step positions as the [earlier inspection](../WP-0083/evidence/trace-20.json). At all 88 count-read entries the previous kernel had finished. Only 298 of 24,547 eligible kernel launches started on the host before the previous kernel finished. The earlier trace had one count read with a preceding kernel still active and 200 such overlaps. Both observations fit [Fable's prediction](../../agent-reports/eld-fixture-fable/WP-0088/005_2026-12-24_research_eld-fixture-fable.md) under recording. They leave GPU waits in other phases open.

The 88 count reads together took 3.412 ms under the recorder. They included 0 ms through previous kernel completion, 1.864 ms from read entry until device copy start, 0.028 ms of transfers and 1.520 ms from transfer completion to bracket exit. The 112 recorded stream synchronization API calls took 2.026 ms together, including those associated with other host transfers. Those clocks overlap. Adding them would double-count work.

### What the stream was doing between operations

| Process-local record | Time in eight steps | Interpretation |
| --- | ---: | --- |
| Kernels and device copies | 46.118 ms | Activity recorded on this stream |
| Gap before the next runtime entry | 326.173 ms | No next submission call yet |
| Gap during that runtime call | 126.835 ms | API call in progress |
| Gap after its return | 54.323 ms | Call returned, device operation has yet to start |
| Window margins | 0.141 ms | Before first and after last operation |

The [partition](README.md#can-we-distinguish-an-earlier-backlog-from-late-issue) exhausts one stream. It includes no observation of other contexts or of what the CPU did between API calls. Those gaps can contain interpreter work, framework work, instrumentation or another wait. We have no evidence that all the gaps are removable. The equivalent window in neighboring slot 78 took 369.555 ms, compared with 553.591 ms in slot 79. This large disturbance rules out an ordinary utilization estimate.

## A shift at the last page marker

The inspection reached its third page marker at token offset 209. The delivery register reached it at 141. During offsets 194–201, only the inspection still needed to prevent early stop. The [guard](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L605) wrote the stop logit eight times in the inspection and zero times in the register. The recorded difference was exactly eight 4-byte uploads. Transfer size and placement support this explanation without proving the values transferred. The [reconstruction](replay.md) checks ordered host transfers at every step and the [original failure](../../coordination/WP-0088/primary-status.json) remains reproducible.

In each of four calls with stream queries (Q) the probe **before launching argmax** returned ready for offsets 0–140 and pending for 141–209. [Opus](../../agent-reports/eld-owner-probe/WP-0088/006_2026-12-24_review_eld-owner-probe.md) independently identified this transition. It is consistent with a guard write draining earlier work before the third marker. After that write ceases, earlier work could remain visible at token selection. Unlike the count read, the choice bracket launches new work. Its first component includes argmax itself. Calling that component a pre-existing backlog would overstate the evidence.

For a descriptive check after seeing this transition, I compared the six steps immediately before it with the next six (offsets 135–140 and 141–146). These positions 962–973 avoid summary refreshes. For each call subtract the earlier mean from the later mean. The median increase in the greedy selection bracket was **0.256 ms per step**, positive in all 64 placement calls (H). Yet the median change in the **whole step** was −0.182 ms, positive in only 25/64. The earlier eight detailed WP-0087 calls gave eight longer selection brackets but only four longer whole steps. The tokens and positions changed. A move in the apparent wait can be visible without a consistent throughput penalty. This comparison was outside the frozen test.

## What happened when the CPU mask changed?

[Astra](../../agent-reports/eld-rd-carbon/WP-0088/001_2026-12-24_research_eld-rd-carbon.md) balanced eligible CPUs in the two-CPU contrasts. Each arm saw all eight selected logical CPUs once per half and once per order. Positive differences favor the second setting. Use the median of the eight paired differences for the descriptive column and the median of four opposite-order block means for the decision. The identical-repeat floor was 290.846 ms for elapsed time and 302.053 ms for decode. Each condition also had to pass the order and consistency checks.

| Reference → alternative | Wins | Median elapsed difference | Balanced difference | Issuer migrations summed over eight calls |
| --- | ---: | ---: | ---: | ---: |
| Unrestricted → unrestricted repeat | 2/8 | −99.7 ms | −70.9 ms | 416 → 297 |
| Unrestricted → CPU 1 | 4/8 | +7.0 ms | −123.8 ms | 264 → 0 |
| Siblings → two cores sharing L3 | 4/8 | +19.2 ms | +151.5 ms | 33 → 55 |
| Two cores sharing L3 → across L3 groups | 4/8 | −3.3 ms | −10.2 ms | 41 → 124 |

None of the three policies passed for elapsed time, decode or combined read time. These tests do not establish equivalence. Pinning assured one logical CPU. It also coincided with 218.9 ms in the run queue versus 33.2 ms unrestricted, and 6,764 versus 1,159 involuntary context switches. Its elapsed median absolute deviation rose from 51.6 to 109.3 ms. The pinned decode times spanned 9.856–10.628 s even with zero migrations. The CPU identity, competition and placement restriction changed together.

Three of eight cross-L3 calls had no measured move at all. The worker visited the second L3 group in only 160 of 1,688 choice samples in that arm. Eligibility differs from actual residence. The sibling arm had a median same-mask difference of 420.4 ms across halves versus 26.8 ms in its same-L3 control, with only four repeated masks each. This is a clue about variability, insufficient for a policy. [Opus](../../agent-reports/eld-owner-probe/WP-0088/002_2026-12-24_review_eld-owner-probe.md) also flagged that restoring the allowed set does not restore the former running CPU. Carryover remains possible.

### Limits that affect the decision

The two flanking comparisons of H against the lighter clock F gave +1,604.0 and +13.9 ms in decode. In the first comparison slots 2 and 3 had two and four intervals exceeding 100 ms respectively. Slot 3 also spent 3.203 s after stop. Both were predeclared controls. Their issuing-thread CPU time was shorter than decode by about 1.90 and 3.53 s respectively. We do not know the cause. A constant adjustment for clock cost would be misleading. All 64 topology calls kept the same probes. With these observations we cannot price a pure cache crossing, infer a general optimal core or explain the [long-run drift](../WP-0087/findings.md).

## Decision and next experiment

[Opus's recheck](../../agent-reports/eld-owner-probe/WP-0088/006_2026-12-24_review_eld-owner-probe.md) and [Neon's independent reconstruction](../../agent-reports/eld-math-reviewer/WP-0088/003_2026-12-24_review_eld-math-reviewer.md) support qualified use of the evidence with the primary withheld. The full host-transfer prediction passed after reconstruction. We verified the frozen code against Git, the supplemental output byte for byte and rejection of host transfers crossing an interval boundary. All 79 B calls matched the full reference, including safety checks. The [sole GPU lease ended](evidence/return.json).

Two distinctions matter for the recommendation. A late GPU at one site can coexist with slower CPU submission elsewhere. The host launches the language head at [line 1167](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1167), before the 1176–1177 bracket, so its unfinished work could overlap argmax. We cannot attribute the 2.074 ms to either operation alone. Also, the recorded count of 3,068.5 launches per ID is a mean over eight steps. Each kernel had a matching runtime launch. The data cannot locate each launch in Python.

**Prioritize the rate of CPU submission.** Neon suggested graph replay or fusion. First investigate graph replay on a fixed-shape, read-only section such as [the single-token router projections](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L365-L377). This lets the team test repeated launch costs while keeping the operations and order fixed. Earlier [fusion and batching](../WP-0068/README.md#what-stays-parked) changed some outputs. Keep the live history, route selection, expert calls and guards outside the proposed capture.

Compare the same saved input in ordinary execution and graph replay. Check identical tensor bytes first. Charge copying inputs and publishing outputs on every use. If setup costs C milliseconds and the measured per-use difference is d milliseconds, the conditional saving for n uses is nd−C, provided the work and costs repeat and there is no new downstream delay. At C=10 and d=0.05, 200 uses just break even. With d≤0 no positive setup cost can be recovered. These are illustrative numbers. Invalid capture, a changed tensor or a gain that disappears by the next dependent result ends that candidate. Only a surviving candidate merits testing entire decode steps and complete pages with setup, reset and output checks included.

Keep topology second. A future comparison could rotate the single-CPU condition across the six physical cores to separate core identity from restriction. Adaptive scheduling stays third. A page marker predicts a change in readiness on this input. It has yet to predict a better CPU placement. Any adaptive proposal should beat the best fixed policy on new documents after paying for observation and switching. No follow-on execution or policy is released.

## How to reproduce the evidence

[Design](README.md) at `5809cf08735555e3cb48a1280c45c840c155e790` · [release](../../coordination/WP-0088/release.json) at `f7942fe07fb737c5ff4e24772536cf17cab47de6` · [489 seals](../../coordination/WP-0088/checks.json) at `b12d1fac29095bafff46ccd4a1b776743b4c50aa` · [reconstruction](recount.py) at `de0ac65f9daa8ea4c0f12fc921c6cfc47ec342e2` · [output](../../coordination/WP-0088/supplement.json) at `f5d1c48a88e7a097fb1ecb7d91c6d934836f06aa`.

From the repository root, CPython 3.12 can confirm the preserved primary failure and separately reconstruct the evidence. The final example is the chair's descriptive marker analysis. It prints the median change in milliseconds and number of positive changes for selection and whole intervals.

```bash
python3 -I -B docs/research/WP-0088/check.py
python3 -I -B docs/research/WP-0088/recount.py | cmp - docs/coordination/WP-0088/supplement.json
python3 -I -B - <<'PY'
from pathlib import Path
from statistics import median
import json

def capture(packet, slot):
    root = Path(f"docs/research/WP-{packet}/evidence")
    return json.loads((root/f"trace-{slot}.json").read_bytes())

for slot in (71,72,74,77):
    t = capture("0088",slot)
    assert [q[0] for q in t["queries"][11::12]] == [True]*141+[False]*69

for packet, slots, mode in [("0088",range(4,68),"H"), ("0087",range(5,69),"D")]:
    results = []
    for slot in slots:
        t = capture(packet,slot)
        if t["mode"] != mode:
            continue
        edges = [x[0] for x in t["choices"]]
        assert [i for i,x in enumerate(t["choices"]) if x[1]==128827]==[0,70,141]
        starts = ([e[1] for e in t["events"] if e[0]==1176] if mode=="H"
                  else t["marks"][t["step"].index("argmax")::len(t["step"])])
        def change(a):
            spans = [y-x for x,y in zip(a,edges[1:],strict=True)]
            return (sum(spans[141:147])-sum(spans[135:141]))/6e6
        results.append((change(starts),change(edges[:-1])))
    print(packet,[(median(col),sum(x>0 for x in col)) for col in zip(*results)])
PY
```
