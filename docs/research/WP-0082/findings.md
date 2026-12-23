# The concentrated delay did not recur. Three-page timing remains unresolved.

After reversing every timed slot, the six-ID schedule finished sooner in seven of eight pairs. It saved **222.564 ms (2.050%)** at the median and **1.801 s** over all eight requests. The earlier two-second episode did not appear in either arm. This time one smaller, broader loss left a two-pair block negative. The prespecified consistency rule still fails.

**Keep native counts as the three-page reference.** The [one-page result](../WP-0080/findings.md) stands on its own. The [first three-page run](../WP-0081/findings.md) and this one both favor six IDs in the typical pair. Total time changed direction between runs. Neither three-page series establishes a repeatable gain or a slowdown.

## What changed under reversal

| Observation | First three-page series | Reversed series |
| --- | ---: | ---: |
| Median paired saving | +176.398 ms | +222.564 ms |
| Sum of A minus B | −329.131 ms | +1,801.118 ms |
| Faster pairs for B | 7/8 | 7/8 |
| Positive two-pair means | 3/4 | 3/4 |
| Median block saving versus hurdle | 130.951 < 324.754 ms | 336.274 > 322.149 ms |
| Only losing pair for B | 4, AB | 6, AB |
| Loss there | 1,952.817 ms | 420.503 ms |
| Concentrated event in the fixed middle window | B, slot 12 | None |

The new margin cleared by 14.125 ms. Pair five saved 140.686 ms but pair six lost 420.503 ms, leaving a mean of −139.909 ms. The decision requires **all four** means to be positive. A positive median decode block saving alone cannot supply that missing condition. The opposite test also failed. Sessions stay separate because reversing order cannot recreate the previous machine state.

### Where the old delay was

The old [B in slot 12](../WP-0081/evidence/trace-12.json) used 4,699.056 ms at positions 928–991, with 30 intervals over 60 ms there. In the new run [A in slot 12](evidence/trace-12.json) took 3,276.160 ms there, 193.943 ms longer than [B in slot 11](evidence/trace-11.json). [B in slot 13](evidence/trace-13.json) took 3,037.173 ms there. Neither slot 12 nor 13 had a single interval over 60 ms anywhere in decode. These adjacent requests belong to different pairs.

No arm met all three [episode criteria](README.md#a-secondary-test-for-recurrence) in any pair. The largest absolute paired middle gap was 237.091 ms, with a maximum absolute adjusted gap of 312.894 ms and a maximum count difference of four. This agrees with [Astra's prediction](../../agent-reports/eld-rd-carbon/WP-0082/001_2026-12-23_research_eld-rd-carbon.md) for this session. The first delay remains unexplained. As [Opus observed](../../agent-reports/eld-owner-probe/WP-0082/002_2026-12-23_review_eld-owner-probe.md), if each B call independently had a one-in-eight chance of an episode, eight calls would miss every episode with probability $(7/8)^8$, about 34%. The actual event rate is unknown.

### What happened in the new losing pair

[A in slot 15](evidence/trace-15.json) finished 420.503 ms ahead of [B in slot 16](evidence/trace-16.json). Of that gap 412.836 ms accrued between the first choice and stop. B spent an extra 88.536 ms in the left window, 163.416 ms in the middle and 157.061 ms on the right. The three windows account for 409.014 ms of the decode gap. Across those 128 steps, B took longer on 92. The middle gap minus both neighboring gaps was **−82.181 ms**. B had six intervals longer than 60 ms, only one of them in the middle. Its slowest interval lasted 74.514 ms, compared with 232.702 ms in the earlier B12.

This is a broad difference relative to the paired A. The [independent reconstruction](../../agent-reports/eld-math-reviewer/WP-0082/003_2026-12-23_review_eld-math-reviewer.md) also noted a 54 MiB drop in free GPU memory during slot 16. I checked the [samples](evidence/observations.json) against [the clock](evidence/time-16.json). Free memory moved from 7,576 to 7,522 MiB while the observed worker allocation remained 7,418 MiB. These samples do not identify the source or timing impact of that change. The clocks include every operation between choices. They cannot assign the difference to expert dispatch, a blocking read, other work, or conditions shared with nearby requests. The table below shows both calls in each pair so that an episode affecting both arms remains visible.

## The full requests

The [plan](../../coordination/WP-0082/plan.md) fixed the order before execution. A uses native counts and B reads six IDs. The [same worker](page_worker.py) includes render, setup, dispatch, generation, restoration, durable output and final drain. Both use full-refresh summary reuse and ordered Entmax. The one stock warm-up, two diagnostics and two matched warm inspections are excluded. The eight timed pairs use milliseconds converted from the [stored nanosecond clocks](../../coordination/WP-0082/summary.json). Savings are A minus B. Each percentage divides by that pair’s A time. Before, decode and after partition each difference at the first choice and stop. All arithmetic uses original clocks before rounding.

| Pair | Order | A, ms | B, ms | Saving, ms | Saving % | Before, ms | Decode, ms | After, ms |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | BA | 11175.139 | 11028.536 | +146.602 | +1.312% | -24.724 | +170.572 | +0.755 |
| 2 | AB | 11136.751 | 10605.879 | +530.872 | +4.767% | +50.332 | +481.605 | -1.064 |
| 3 | AB | 10997.846 | 10759.941 | +237.905 | +2.163% | +6.239 | +229.874 | +1.793 |
| 4 | BA | 11172.638 | 10674.704 | +497.934 | +4.457% | +4.695 | +491.662 | +1.576 |
| 5 | BA | 10875.828 | 10735.142 | +140.686 | +1.294% | -18.031 | +158.582 | +0.135 |
| 6 | AB | 10774.035 | 11194.538 | -420.503 | -3.903% | -8.297 | -412.836 | +0.629 |
| 7 | AB | 10915.196 | 10454.796 | +460.399 | +4.218% | +17.133 | +442.566 | +0.700 |
| 8 | BA | 10699.697 | 10492.475 | +207.222 | +1.937% | +5.267 | +202.967 | -1.012 |

B won three of four AB pairs and all four BA pairs. Their median savings were +349.152 and +176.912 ms respectively. The four block means were +338.737, +367.920, -139.909, +333.811 ms. With median absolute deviation 17.054 ms and median absolute order half-difference 161.075 ms, the [rule](README.md#fixed-experiment) compares the block median of +336.274 ms with a strict threshold of 322.149 ms. The median decode block saving was +324.428 ms.

The eight requests took 87.747 s for A and 85.946 s for B. The total signed saving of +1801.118 ms comprised +32.614 ms before the first choice, +1764.993 ms during decode and +3.511 ms after stop.

## Where time went

The [predeclared windows](README.md#a-secondary-test-for-recurrence) use differences between adjacent choice timestamps. Each cell gives **milliseconds / count over 60 ms**. L covers 32 steps including the change at position 898. M covers 64 steps at positions 928–991. R covers the next 32. Full decode includes all 210 intervals. The final column is the longest single interval in the request.

| Slot | Arm | L | M | R | Full decode | Maximum, ms |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: |
| 5 | B | 1571.992 / 0 | 3055.558 / 0 | 1643.766 / 0 | 10392.747 / 4 | 68.482 |
| 6 | A | 1593.859 / 0 | 3292.649 / 4 | 1546.095 / 0 | 10563.319 / 4 | 71.140 |
| 7 | A | 1574.759 / 0 | 3163.005 / 0 | 1557.127 / 0 | 10471.268 / 4 | 65.257 |
| 8 | B | 1516.587 / 0 | 2964.328 / 0 | 1511.613 / 0 | 9989.663 / 0 | 58.555 |
| 9 | A | 1561.360 / 0 | 3127.024 / 0 | 1606.180 / 0 | 10377.143 / 1 | 60.828 |
| 10 | B | 1608.778 / 0 | 3015.544 / 0 | 1533.897 / 0 | 10147.269 / 0 | 57.442 |
| 11 | B | 1504.739 / 0 | 3082.217 / 0 | 1555.472 / 0 | 10063.741 / 0 | 55.451 |
| 12 | A | 1588.603 / 0 | 3276.160 / 0 | 1556.044 / 0 | 10555.404 / 0 | 58.717 |
| 13 | B | 1573.896 / 0 | 3037.173 / 0 | 1600.086 / 0 | 10101.049 / 0 | 58.368 |
| 14 | A | 1583.738 / 0 | 3051.076 / 0 | 1560.684 / 1 | 10259.631 / 1 | 62.096 |
| 15 | A | 1547.574 / 0 | 3079.429 / 0 | 1516.271 / 0 | 10156.087 / 0 | 58.793 |
| 16 | B | 1636.110 / 1 | 3242.845 / 1 | 1673.332 / 4 | 10568.923 / 6 | 74.514 |
| 17 | A | 1551.876 / 0 | 3062.634 / 0 | 1525.550 / 0 | 10293.945 / 0 | 57.727 |
| 18 | B | 1479.403 / 0 | 2988.077 / 0 | 1499.997 / 0 | 9851.378 / 0 | 54.497 |
| 19 | B | 1580.697 / 0 | 2952.349 / 0 | 1489.886 / 0 | 9880.409 / 0 | 54.941 |
| 20 | A | 1505.536 / 0 | 3075.811 / 0 | 1507.365 / 0 | 10083.376 / 0 | 59.566 |

The next table measures **cost in B minus cost in A**. A positive value now means B was slower. The adjustment subtracts both neighboring differences from the middle difference. A concentrated episode requires a cost of at least 1,000 ms on both measures and 16 extra slow intervals in the same direction.

| Pair | A slot | B slot | Middle cost, ms | Adjusted cost, ms | Extra slow intervals | Flagged arm |
| ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 1 | 6 | 5 | -237.091 | -312.894 | -4 | — |
| 2 | 7 | 8 | -198.677 | -94.991 | 0 | — |
| 3 | 9 | 10 | -111.480 | -86.616 | 0 | — |
| 4 | 12 | 11 | -193.943 | -109.507 | 0 | — |
| 5 | 14 | 13 | -13.902 | -43.463 | 0 | — |
| 6 | 15 | 16 | +163.416 | -82.181 | 1 | — |
| 7 | 17 | 18 | -74.557 | +23.469 | 0 | — |
| 8 | 20 | 19 | -123.462 | -181.144 | 0 | — |

## Exactness and limits

All 20 inspection calls matched [archived stock](../WP-0074/evidence/output-5.json) byte for byte with 827 prompt tokens, 210 emitted IDs and stop. The [A diagnostic](evidence/trace-1.json) and [B diagnostic](evidence/trace-2.json) agreed on native prefill, 2,310 single-row schedules, 13,860 routed expert calls, shared results, 2,520 attention visits and the two page changes. Both diagnostics observed one explicit host read per visit. The schedule payload fell from 1,182,720 to 110,880 bytes. Actual wait time is unknown. Exact equivalence preserves the [existing OCR errors](../WP-0074/findings.md). No attempt failed, timed out or required a retry.

## Next decision

I recommend parking further repeats on this window. The original event was absent and a different delay still mattered. Another short series has limited power to identify rare disturbances. If dispatch is revisited, first compare against adjacent native-versus-native controls on the same frozen inputs. Similar broad losses with no arm change would show that background variation can produce such a difference. A repeatable excess limited to six-ID calls would motivate timing the route itself. Both need an independent design and release.

For the [priority list](../WP-0068/README.md#recommended-order), return to the deferred history question before the CPU helper. First separate the cost of copying, conversions and attention on existing prefixes as proposed in [WP-0079](../WP-0079/findings.md#when-to-move-history-ahead). Nothing here establishes that changing the history buffer will pay. Keep the [larger document and page checkpoint](../WP-0081/scale-checkpoint.md) after priority five. These results concern only the marginal dispatch change on the same three-page workload.

## Reproduce offline

From the root with CPython 3.12, run the checks and compare the reconstruction with the [frozen evidence](../../coordination/WP-0082/checks.json). The final snippet counts slower intervals in pair six using the original choice times.

```sh
python3 -I -B docs/research/WP-0082/check.py
python3 -I -B docs/research/WP-0082/report.py | cmp - docs/coordination/WP-0082/summary.json
```

```python
from pathlib import Path
from itertools import pairwise
from statistics import median
import json
p=Path('docs/research/WP-0082/evidence')
def times(i):
    edges=json.loads((p/f'trace-{i}.json').read_text())['choices']
    return [b[0]-a[0] for a,b in pairwise(edges)]
a,b=times(15),times(16)
cost=[y-x for x,y in zip(a,b,strict=True)]
for lo,hi in ((0,69),(69,101),(101,165),(165,197),(197,210),(69,197),(0,210)):
    print(lo,hi,sum(cost[lo:hi]),sum(x>0 for x in cost[lo:hi]),median(cost[lo:hi]))
print([(i,sum(t>60_000_000 for t in times(i))) for i in range(5,21)])
```

The live lease checked the source reviewer and [route receipt](../../coordination/WP-0082/source-review.json). As Neon observed, the standalone timing replay does not check the reviewer. Reproduce that additional check offline with the following snippet.

```python
from pathlib import Path
import json, hashlib
p = Path("docs/coordination/WP-0082")
review = json.loads((p/"source-review.json").read_bytes())
release = json.loads((p/"release.json").read_bytes())
assert review["publication"] == release["review"]
assert review["start_revision"] == release["source"]
assert review["owner"] == "eld-owner-probe" and review["session"]
assert review["metered_models"] == [review["model_requested"]] == ["claude-opus-5-6"]
assert review["effort_requested"] == "xhigh" and not review["effort_metered"]
assert review["status"] == "success" and review["exit"] == 0 and review["worktree_clean"]
assert hashlib.sha256(Path(review["report"]).read_bytes()).hexdigest() == review["return_sha256"]
```
