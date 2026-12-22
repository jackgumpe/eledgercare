# Why computing 89.74% fewer block summaries barely changed latency

**The first optimization skipped whole calls. The second made the same calls smaller.** On the original page the full refresh and the incremental cache both rebuilt summaries 156 times. In the new Linux diagnostic, avoiding repeated work and padding saved **6.091 ms** on average. Managing the incremental cache added **6.525 ms** against the same pre-sliced calculation. That left the incremental path **0.434 ms slower on average** across the isolated sequences.

The [page result](../WP-0072/findings.md) poses two separate questions. This experiment explains why a large reduction in block count need not speed up the summary routine. It leaves the cause of the page's **45.42 ms** median difference open. Retain the [WP-0071 full refresh](../WP-0071/findings.md) as the research reference.

[Equations, assumptions and decision rules](README.md) · [Measured results](../../coordination/WP-0073/summary.json) · [Individual records](evidence/) · [Offline reconstruction](report.py)

## What the model reuses

A block summary is a weighted average of 32 key vectors. Once that block is complete, the learned vector that weights its rows is fixed for the layer. A new token does not change the block's average. **The scores still depend on the current query.** Each token supplies a new one. The router scores the summary table against that query, checks which blocks are eligible, selects candidates and applies attention.

At position 320, for example, block 10 has just begun. The full refresh uses one tensor with 11 block slots. Its last slot holds one real key and 31 padding rows. The incremental builder reuses blocks 0 through 8, computes block 9 and leaves a placeholder in slot 10, which cannot pass the mask. Both call the [same reduction code](../WP-0070/bench.py#L34-L57) once per layer. The shape changes from `[1, 11, 32, 128]` to `[1, 1, 32, 128]`. The multiplication, sums, maximum, exponentials, normalization and weighted sum still run. The [incremental code](../WP-0072/incremental.py#L22-L47) also updates persistent storage.

| Work across 12 layers on the original page | Stock | Full refresh | Incremental |
| --- | ---: | ---: | ---: |
| Calls to build summaries | 4,356 | 156 | 156 |
| Block slots fed to those reductions | 64,836 | 2,340 | 240 |
| Calls to score the current query | 4,356 | 4,356 | 4,356 |
| Columns scored before masking, summed across calls | 64,836 | 64,836 | 64,836 |

The [original 7.49% page improvement](../WP-0071/findings.md) accompanied the removal of 4,200 entire calls. At positions 279 through 641, each layer now updates once initially and at 12 crossings. The full refresh therefore processes 12 × (9 + 10 + … + 21) slots. The incremental version processes 12 × (8 + 12). The 89.74% reduction counts 32-row slots including padding. Counting only non-padding rows gives 70,320 and 7,680. Neither ratio measures runtime.

## Where the saving went

The [diagnostic](experiment.py) uses the same builders, positions and vector dimensions with seeded synthetic keys and one distinct summary vector per layer. It loads no model. Each of 24 rounds runs all six methods in a balanced order on the same RTX 5070 Ti. Each measurement covers a complete update sequence, including engine creation and a final device drain. One excluded verification round compared every returned completed range with the corresponding full-refresh bytes. Timed rounds checked work and the final returned ranges. All checks passed.

| Method | Calls | Slots | Median elapsed, ms | Mean elapsed, ms |
| --- | ---: | ---: | ---: | ---: |
| A · Full refresh, padding inside | 156 | 2,340 | 42.052 | 42.429 |
| P · Prepare padding before timing | 156 | 2,340 | 36.973 | 37.142 |
| C · Supply only complete prefixes | 156 | 2,184 | 37.073 | 37.183 |
| S · Supply only new blocks, already sliced | 156 | 240 | 36.165 | 36.338 |
| B · Incremental builder with storage | 156 | 240 | 42.710 | 42.863 |
| G · Give each layer its entire future history of complete blocks | 12 | 240 | 2.889 | 2.967 |

**Reading the controls.** A and B are the two original builders. P moves padding outside the clock and treats the extra zeros in the ignored active column as present. C drops that column. S receives preselected segments and retains no complete table. G sees all 20 completed blocks for each layer in advance. P, C, S and G test explanations. They lack parts of the live contract.

| Change within a round | Paired median time saved, ms | Paired mean time saved, ms | Faster after change |
| --- | ---: | ---: | ---: |
| A → P · Move padding out of the loop | +5.053 | +5.287 | 24/24 |
| P → C · Drop the final column | −0.005 | −0.040 | 12/24 |
| C → S · Shrink unpadded inputs at fixed call count | +0.835 | +0.844 | 21/24 |
| S → B · Restore slicing, checks, storage, growth and output views | −6.601 | −6.525 | 0/24 |
| **A → B · Actual implementation comparison** | **−0.625** | **−0.434** | **6/24** |
| S → G · Group identical completed blocks by layer | +33.168 | +33.371 | 24/24 |

The means add because each row uses the same 24 rounds. The first three changes together saved 6.091 ms. Adding the append path cost 6.525 ms. The direct A to B difference matches the sum before rounding in every round. Medians need their own paired calculation. A to B ranged from a 2.465 ms loss to a 4.606 ms gain. Neither direction met the 20-win consistency rule. The conclusion is that the incremental method did not provide a reliable gain.

**Width mattered a little.** The unpadded comparison C to S removed 89.01% of slots while saving a paired median 2.27% of C's time. The effect was positive in 21 rounds and small under the 10% rule. Moving padding outside the clock had a much larger effect. That comparison includes the change in validity mask and input layout. It does not isolate a padding kernel.

**Repeated calls mattered a lot.** S and G compute the same 240 completed means with the same heads. The paired median saving was 91.99% when 156 calls became 12. This also changes shape, reuse and memory access. The control shows a strong cost associated with repeating the work in small calls. It cannot apportion the cost among Python, PyTorch dispatch, CUDA launches, allocation and device execution. Grouping would require future keys before earlier tokens have been generated. The 91.99% result applies only to the isolated control.

## Independent ways to check that interpretation

**What the code asks PyTorch to do.** The [CPU operator trace](evidence/cpu.json) of the same synthetic loops shows exactly the same operator counts for C and S despite their ninefold volume difference. A and B each issue 468 tensor sums, 156 exponentials and 312 mask reductions. B removes 312 padding operations. It adds 168 explicit copies, comprising 156 writes and 12 growth copies, plus slicing, allocations and views. Some entries only change tensor metadata. None of these counts is a CUDA timing.

**What an older GPU trace actually saw.** A post-hoc split of the [stock WP-0069 trace](../WP-0069/findings.md) counts matched kernel launches whose host call began in the summary region. At padded positions 477 and 478 the count was 312 across 12 layers at width 15. At positions 480 through 484 it was still 312 at width 16. At 479, with no padding, it was 288. This independently illustrates why a wider input need not create more launches. That short trace used the stock routine under heavy instrumentation. It cannot supply launch counts or times for these six controls.

**What the clocks allow.** In the synthetic A sequence the median elapsed time was 42.052 ms, the median issuing thread CPU time was 41.990 ms and the median final device wait was 0.020 ms. Earlier GPU work can overlap host work, and CPU time can include polling. A brief final wait cannot identify where time was spent earlier. The [source reviewer](../../agent-reports/eld-owner-probe/WP-0073/001_2026-12-22_review_eld-owner-probe.md) also flagged possible noise from the device observer. As a sensitivity check, removing only pairs with an observation timestamp in either timed loop gave median A to B savings of −0.675 ms over 19 pairs, C to S +0.791 ms over 22 and S to G +33.132 ms over 23. A timestamp does not span the whole polling operation. All 24 pairs remain in the primary analysis.

## Why the page could still be slower

The earlier [isolated replay on real page keys](../WP-0072/updates.py) measured 43.128 ms for A against a 16,574 ms A page median. Their ratio is about 0.26%. The schedules differ, so this is a scale comparison only. It cannot establish a page fraction or an upper bound. The real-key replay found a median paired loss of 0.212 ms and three incremental wins in eight pairs. The synthetic loss of 0.625 ms is likewise small relative to the page difference. The two experiments use different data, storage and run conditions.

The page receipts let us ask whether the extra time accumulated at the 13 positions where the changed code ran. Use A minus B throughout, with positive values meaning incremental saved time. Each interval spans consecutive token choices across all layers. The last column compares each of the 12 interior crossings with its immediate neighbors, then takes the median per crossing.

| Original paired slots A, B | Whole page, ms | 13 update intervals, ms | 350 other intervals, ms | Local difference, ms per crossing |
| --- | ---: | ---: | ---: | ---: |
| 4, 5 | −40.709 | +15.218 | −68.522 | −0.316 |
| 7, 6 | −14.351 | +3.960 | −17.889 | +0.215 |
| 9, 8 | −50.129 | −0.287 | −51.426 | +0.683 |
| 10, 11 | −325.947 | +7.909 | −324.807 | +1.215 |

The two interval columns sum to time after the first choice through the stop choice. Rendering, initial work and finalization are also in the whole page. The incremental version accumulated more elapsed time **between updates** in all four pairs. A simple explanation in which the entire page loss comes from synchronous update overhead at the crossings fits poorly. The intervals still include many other operations. Deferred execution, memory effects or ordinary timing variation could shift work across boundaries. Four pairs on a single document do not resolve those possibilities.

## Decision

Keep the full refresh for the next comparison against stock on varied synthetic documents. If we revisit the incremental method, the most informative small experiment would keep 156 calls and identical new blocks, then add slicing, writing to a preallocated table and geometric growth separately. Use the same parity and balanced timing checks. If most of the 6.525 ms remains with preallocated storage, growth is a weak target. Even removing the whole measured storage cost would leave only a small isolated saving here. This study supplies no crossover length for long documents, accuracy change or production recommendation.

**Review and scope.** The [independent outcome review](../../agent-reports/eld-math-reviewer/WP-0073/002_2026-12-22_review_eld-math-reviewer.md) reproduced the accounting, accepted the diagnostic and recommended moving on to document variation. It reads the clocks as evidence that eager host dispatch dominates. I retain that as a plausible explanation. As the reviewer also notes, CPU polling and overlapped device work can produce a similar pattern. The paired comparisons establish sensitivity to repeated calls and the cost of the append path as a whole. The page thread clock covers the entire request. Only elapsed time can be split at choices here. The six methods were balanced by design. Device observations were periodic and uneven across methods. These limits leave the decision unchanged.

## Reproduction notes

Use [the offline commands](README.md#offline-reconstruction) for the main result. To reproduce the exploratory stock count and sensitivity check from the repository root, run the following on CPython 3.12. The stock labels are changed in memory only.

```sh
python3 -I -B - <<'PY'
import sys
sys.path.insert(0,"docs/research/WP-0069")
from launches import HERE, LO, HI, join, audit, activities
root = HERE/"evidence"
trace = audit(root)[1][6]
for p in range(LO,HI):
    for site in trace["sites"][str(p)]:
        if site[2]=="summaries":
            site[2]=f"summary at {p}"
out=join(trace,activities(root,trace))
print(out["kernels"],{k:n for k,n in out["launches_by_site"].items() if k.startswith("summary")})
PY

python3 -I -B - <<'PY'
import json
from pathlib import Path
from statistics import median
root = Path("docs/research/WP-0073/evidence")
def read(name):
    return json.loads((root/(name+".json")).read_bytes())
samples = [r["mono"] for r in read("observations")]
for x,y in ("AB","CS","SG"):
    saved = []
    for j in range(1,25):
        u,v = [read(f"pass-{j}-{arm}") for arm in (x,y)]
        if any(r["start"] <= t <= r["end"] for r in (u,v) for t in samples):
            continue
        saved.append((u["end"]-u["start"])-(v["end"]-v["start"]))
    print(x+y,len(saved),median(saved)/1e6)
PY
```

Frozen method `68c1148e3bf3179a5005b5c4c314b57dbfc82373`, [one-use release](../../coordination/WP-0073/release.json) `f1a8da8a7a5a6c358402afb05c4046225bfe2747`, [evidence](../../coordination/WP-0073/checks.json) `5c59471003380196947123304411a8eb631504e8`. [Lease returned](evidence/return.json). The test loaded no model and made no new OCR requests or persistent runtime changes. No successor run is released.
