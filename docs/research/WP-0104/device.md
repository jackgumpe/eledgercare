# Can GPU dispatch win when the two rows choose different experts?

**First compare a disjoint pair with two independent rows and a serial singleton on one routed layer.** A histogram alone cannot tell us whether removing host scheduling helps. Use the same gate records to test a second design that reuses weight tiles when experts coincide. A faster serial decoder is a useful outcome even if prediction loses.

[WP-0103](../WP-0103/findings.md) measured four triples per synthetic window. A is optimized serial. P stages a second position on a guess. C reuses the checked position in P. Against A the mean deficits for P and C were 1,335.960 and 1,312.191 ms short, 13,012.154 and 10,913.836 ms dense. C's loss against A cleared the variation rule on dense and stayed unresolved on short. These clocks identify neither expert overlap nor dispatch cost.

## Three schedules with the same logical outputs

In [P](../WP-0100/transaction.py) and [C](../WP-0103/checked.py), attention row one needs row zero's appended layer state. Wait until both post-attention normalized inputs exist. Preserve separate width-one gates. In each [routed layer](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L824) let r index the physical row, j its original gate slot 0 through 5, e[r,j] the selected expert among 64 and w[r,j] the weight. Require distinct IDs within a row.

**Paired counts control.** Compute both gates and return two 64-entry count vectors in one copy. Keep each original sorted expert loop, inverse permutation and weighting. Two returns become one with unchanged logical payload. Delaying the first expert until the second gate completes and packing both vectors can erase the gain. Hold gate order fixed in a second control with two separate returns. A retains one return per routed layer.

**Slot dispatch.** Launch a fixed GPU grid over six slots for one row or twelve for a pair. Each output tile reads e[r,j] and indexes a checked, immutable table of device addresses and strides. Use separate ordered stages for gate and up projections, SiLU and multiplication, then down projection. Preserve intermediate rounding. Write directly to slot (r,j). This removes the count return and host expert loop. Even disjoint rows can share launches. With no concurrent execution the only savings might be in submission and packing. Charge table setup, indirect loads, scratch, ordering and teardown. Check indices before dereference, surface faults before publication and charge any fence. Hold weights and buffers alive through the final consumer. A uses the six-slot version.

**Expert dispatch.** On pairs, instead construct a private 64-by-two device table mapping (expert,row) to slot or absent. Reset it before each use. Schedule output tiles by expert. Empty entries skip weight reads. Where both rows select an expert, load each matrix tile once into the block and update independent accumulators for the two inputs. Separate kernels on the request stream order dependent stages. Charge table construction, idle blocks, extra registers and any lost occupancy. Keep slot dispatch on singles and A.

With m common experts there are 12 − m distinct matrices per projection by inclusion and exclusion, still twelve row evaluations. The [BF16 dimensions](../../../research/astra/sources/hf-config.json.txt) imply 3 × 1,280 × 896 × 2 = 6,881,280 weight bytes per routed expert. At m = 2, ideal loads fall from twelve sets to ten, saving 13.125 MiB of logical reads. Cache hits and tile reloads make actual memory traffic unknown.

Both grids assign each (r,j) exactly once by within-row uniqueness. For pure experts and identical arithmetic this recovers the native slot tensor. An expert shared at slots 0 and 5 must produce two outputs, even if row one is later discarded. Reusing the first output breaks even an identity expert on unequal inputs. Preserve the original cast to weight dtype, multiply, ordered slot reduction, cast back and separate shared-expert addition. A changed dot-product order can change bytes. Never accumulate by completion order. Preserve [branch isolation](../WP-0103/probe.py), repeat and page guards, callback order and stop. Discarded rows pay full cost. Install row one only on matching native continuation.

## When would the ranking reverse?

Per request let D count post-prompt serial choices including stop, B guesses and X discards including first-row stop. Both predictors process D + X rows per layer. For either predictor let G be its mean deficit to A in ms. Assume fixed choices and additive net savings. Let a be ms saved per routed row on both paths by slot dispatch, s an extra saving per routed pair. Serial saves 11Da and prediction saves 11[(D + X)a + Bs]. Expert dispatch additionally saves u per common expert and costs v per routed pair. Using mean overlap M over all 11B pairs gives

    slot gap = G − 11(Xa + Bs)
    expert gap = slot gap − 11B(Mu − v).

Include differential setup in net costs. A negative gap beats improved serial. Paired counts saving q per routed pair instead leaves G − 11Bq against old A, or G − 11Bq + 11Da against faster slot A. Combining CPU counts with device dispatch double counts the same dependency.

For dense C use D = 2,878, B = 1,326 and X = 345. **Illustrative ms only.** Set a = 0.2, s = 0.6, u = v = 0.1 and q = 0.8. Paired counts beat old A by 755 ms yet trail improved A by 5,577 ms. Slots trail by 1,403 ms. Expert dispatch trails by 2,862 ms at zero overlap but leads by 55 ms at M = 2. The same savings leave original P behind even at M = 2. That small hypothetical lead would not resolve the observed variation.

## First separating test

After separate review, compare synchronized gate-through-combination times and exact intermediate bytes on fixed singleton, disjoint, two-common and reversed-slot fully common fixtures. Use both host controls and both grids. No overlap benefit is possible on the disjoint control. Compare one twelve-slot grid per stage against two six-slot grids using identical arithmetic. A flat or losing result there weakens the shared-launch hypothesis. If pair savings fail to repay expert scheduling, park that design.

Count actual routes separately, including rejected guesses. Only exact survivors merit the [same warmed whole-request checks](../../coordination/WP-0103/plan.md) against original and improved A, P and C. Require four wins and median saving above repeat variation per window, from rendering through synchronized cleanup. Any changed retained byte rejects the variant. Failed controls or incomplete trials withhold timing. [Budgets](../../coordination/WP-0103/budget.json) and sources pinned at `97e0d427aeb063af4d93aad10c3c70d5e2a8323f`. No device work performed.
