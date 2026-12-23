# Does a separate CPU thread help the next decision?

**Drop the helper for this workload.** The repetition guard can get its CPU inputs early. A thread can prepare the correct mask privately, but passing each job and result costs more than updating the same small index locally. Even with the wait excluded, the helper lost all twelve comparisons on each of the three streams.

## What changed the answer?

A comparison with the original scanner alone would favor a thread on all three streams by median time. That would attribute the benefit of reusing earlier work to parallel execution. The [four-mode comparison](README.md#how-could-the-helper-qualify) holds the rolling algorithm fixed between I, H and Q. It also shows why independent inputs are necessary and insufficient for useful overlap.

| CPU sequence | S scan | I local index | H immediate helper | Q ready helper | H minus I | Q minus I |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Order, 222 IDs | 5.805 | 0.260 | 3.399 | 0.727 | 3.136 | 0.465 |
| Inspection, 210 IDs | 6.829 | 0.225 | 3.157 | 0.703 | 2.933 | 0.477 |
| Constructed stress, 2,100 IDs | 490.947 | 2.504 | 34.203 | 5.077 | 31.663 | 2.464 |

Milliseconds for an entire CPU sequence including seed and reset. First four columns are median charged times over 12 observations each. The last two are medians of within-row differences. Rounding is independent. The same local index beat S, H and Q in every matched row and every four-row block. The complete immediate-helper loop was also slower than the local loop on every stream. All 144 assigned observations appear in the [raw timings](timing.jsonl), with every [block sum and comparison](../../coordination/WP-0084/summary.json) retained. Each observation replays a fixed sequence. These are repeated timings on one machine.

To distinguish startup costs from the handoff, remove **both** setup and reset from Q and compare just its send plus already-ready receive with **all** of I. Even the smallest excess in the twelve pairs per input was positive. It was 0.137 ms on the order, 0.104 ms on the inspection and 0.783 ms on stress. This is a secondary diagnostic. The decision already followed from the frozen test. Reusing the same worker across requests would need to change the per-token cost too.

## Why the long case matters

The [pinned native function](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623) scans 13,301 windows on the order and 15,576 on the inspection. Neither stream ever banned an ID. [Astra's stress sequence](../../agent-reports/eld-rd-carbon/WP-0084/001_2026-12-23_research_eld-rd-carbon.md) forces 1,555,785 windows and 59 nonempty decisions. There were 1,274 banned IDs counted across all decisions, with at most 28 at once. The rolling index requires only 2,066 inserts and 1,076 expirations. All three modes using the index reproduced every native ban set. Both the original and replacement answer empty before the first complete 35-gram.

The stress case is a constructed sequence of integers. No page was generated in this test. The scan uses a recording sink and the CPU benchmark omits model calls, device writes, live interpreter contention and observer integration. The ready-helper clock deliberately leaves out the wait. Its actual whole loop took a median 3.689, 3.481 and 31.375 ms respectively. Sending work to a different execution environment or batching multiple independent requests would require its own comparison.

[Opus](../../agent-reports/eld-owner-probe/WP-0084/002_2026-12-23_review_eld-owner-probe.md) accepted the source and identified a further constraint. The last expert calls and language head could still be executing while the guard runs. Earlier CPU readiness can disappear at this join. The whole-loop check had zero helper wins on each stream, so either reading of the directional check yields the same decision. Host affinity and background load were not captured. The replay aborts on a worker exception and never reuses a failed mailbox.

[Neon](../../agent-reports/eld-math-reviewer/WP-0084/003_2026-12-23_review_eld-math-reviewer.md) independently reconstructed all 144 measurements and sharpened the expiry example. Repeating only sevens illustrates the counts but **does not expose an erase-then-reinsert bug**. The same successor comes right back. The shorter exhaustive tests do detect that class. For a direct check at K=35 and W=128, use 36 sevens, 59 eights and 34 sevens. At t=129 start 0 expires, start 1 still bans 7 and start 2 bans 8. The new gram begins with 8, so it cannot repair accidental deletion of 7. The chair verified both values with the frozen scanner and index.

## What enters the scale checkpoint?

Keep the original repetition guard. The local index remains an isolated research result. The [scale comparison](../WP-0081/scale-checkpoint.md) should compare unmodified native Linux with [summary reuse](../WP-0074/reuse.py) plus [ordered Entmax](../WP-0077/isolate.py), retaining native history and dispatch. Track observed output length and resets. A 12-page document in four separate requests resets the repetition window three times. Its total ID count alone would overstate the work of one continuous scan.

If long natural generations expose a material guard delay, compare the local index alone to native scanning on exactly those prefixes. Require identical decisions, guard calls, page ownership and output, and measure through the next choice and completion including state initialization and disposal. A flat consumer finish would defeat the performance hypothesis even if preparation got faster.

## Reproduce offline

Run `python3 -I -B docs/research/WP-0084/check.py` and `python3 -I -B docs/research/WP-0084/report.py` from the root on CPython 3.12. To reproduce the extra lifecycle sensitivity, read the raw file in its original order.

```python
import json
from pathlib import Path
p = Path("docs/research/WP-0084/timing.jsonl")
rows = [json.loads(x) for x in p.read_text().splitlines()[1:]]
for case in ("order","inspection","stress"):
    q = [r for r in rows if r["case"]==case and r["mode"]=="Q"]
    i = [r for r in rows if r["case"]==case and r["mode"]=="I"]
    print(case,min(x["prep"]+x["collect"]-y["charge"] for x,y in zip(q,i,strict=True)))

import sys
sys.path.insert(0,str(p.parent))
from guard import Rolling,load
from series import reference
ids = [7]*36+[8]*59+[7]*34
idx = Rolling(128)
assert [idx.push(x) for x in ids][-1]==reference(load()[0],ids,128)[-1]=={7,8}
```
