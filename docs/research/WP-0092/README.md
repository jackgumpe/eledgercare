# Does persistent router replay help a complete 48-page register?

[WP-0090](../WP-0090/findings.md) saw an 11.58% paired median saving on dense pages 4–6 with first-use capture. [WP-0091](../WP-0091/findings.md) found no additional reservation in the 39 calls following capture when repeating a short input. The unanswered question is whether keeping graphs across sixteen different three-page requests preserves exact results, controls memory and shortens a complete document including the join. A 16 s gain on one dense request could be erased by fifteen 1 s penalties and a 2 s slower join.

## What stays alive?

The [source register and truth](../WP-0086/findings.md) comprise 48 synthetic pages, 111 order numbers and 2,423 words in sixteen consecutive, nonoverlapping three-page windows w01…w16. Together they emit 6,105 IDs. One worker keeps the model loaded. Each window starts a fresh 827-ID prompt with new summary, history, witness and stop state. The register never forms a single 48-page context. All measured calls keep the Linux combination of summary reuse and ordered Entmax. E runs the router eagerly and P replays the same projection. No changes to attention, placement or scheduling.

We use the **unchanged** [WP-0091 graph code](../WP-0091/replay.py) and [allocator collector](../WP-0091/allocator.py) at `2577483ee08cc34e33e057444b18b72a67c825f3`. Its [definitions, measurement identities and lifetime assumptions](../WP-0091/README.md) and the [projection argument](../WP-0090/README.md) apply. Within layer l = 0…11 the captured function takes BF16 hidden state of shape (1,1,1280) and two rotary inputs of shape (1,1,128). It returns a query and a key, both FP32 of shape (1,1,128). Each replay copies all three live inputs into fixed buffers and publishes clones of both outputs. A single side stream serves all captures. The producer and capture stream drain before handoff. Fresh histories consume cloned keys, so later input copies cannot change earlier appends. This assumes serial requests, stable router and parameter identities, unchanged shape, type, stride and device, and the same consumer stream. A borrowed view could pass an immediate test yet change on the next overwrite.

The [lifetime map](experiment.py) assigns a set of twelve graphs to each measured P document. Capture from the first live decode inputs of w01. After each window with n emitted IDs the count at every layer increases by n. Starting at zero, induction gives 6,105 visits per layer at the end of w16, hence 73,260 publications. Setup launches are excluded from that count. Drain, release and restore on w16. Each timed P document pays the full setup and disposal cost. Only the first use incurs side-stream creation. This deliberately repeats acquisition to avoid an optimistic steady-state timing.

Two excluded diagnostic documents share a separate set across all 32 windows. Compare every query and key to an eager recomputation and recheck previous results after the next replay of the same layer, including the w16→w01 transition. Require 146,520 direct and 146,508 delayed pair checks. The last pair per layer lacks a subsequent overwrite. Match all sixteen per-layer digest sequences across the two passes and compare w02 and w09 to WP-0090. Only diagnostic calls read back each projection. Every measured and diagnostic window must match its exact WP-0086 stock bytes including IDs, termination, parsed output, links and witness. Assemble all 48 pages and sixteen digests in source order, compare the joined bytes and verify them against the independent synthetic truth.

## Measure the saving and its breadth

One stock warm-up precedes the [eight rounds proposed by Astra](../../agent-reports/eld-rd-carbon/WP-0092/001_2026-12-26_research_eld-rd-carbon.md). A comparison pairs E with P. A separate control pairs E with E, labeling the controls in the same order. The eight E/P orders are EP PE PE EP twice, with each order twice before and twice after its controls. Every P has an immediately preceding E and two subsequent E documents. The [schedule](experiment.py) is fixed before measurement.

The first synchronized clock starts before rendering w01. Stop after mapping, joining, durable document publication and a final drain. For document j let Tⱼ be elapsed nanoseconds. Window i has synchronized duration Wᵢ from its render to durable output and contains decode Dᵢ from the first choice through natural stop. Let Gᵢ be time between one window ending and the next starting and J time from the last window ending to the document clock stopping. Then

```text
Tⱼ = Σᵢ₌₁…₁₆ Dᵢ + Σᵢ₌₁…₁₆ (Wᵢ − Dᵢ) + Σᵢ₌₁…₁₅ Gᵢ + J.
```

The endpoints telescope. This includes all inter-window checks, resets and record writes. The first capture is inside D₁ and disposal inside W₁₆. Never add these costs twice. Warm-up, loading, the first pre-window resource sample, post-publication audits and diagnostic documents are excluded. A slower above-window path can absorb genuine decode savings. Summing request timers alone could miss it.

For each outcome, pair differences d = E − P in ns and reductions 100d/E in percent. For controls orient d by the same labels. The [paired rule](../WP-0086/series.py#L62) averages the two opposite-order differences u,v in each adjacent two-round block, q=(u+v)/2. An equal additive order bias cancels in q and appears in r=(u−v)/2. Require at least seven strict wins including at least three per order, all four q positive and

```text
m = median(q) > 2 max(median(|q − m|), median(|r|)).
```

Mirror the test for a slowdown. Veto a conclusion if the eager controls themselves qualify in either direction. Require |m| strictly above the largest two-round mean of absolute control differences. Otherwise report unresolved. These deterministic rules do not supply population confidence intervals. The eight pairs concern one synthetic register and one loaded machine.

* **Recovery** requires faster whole documents and summed decode plus positive total elapsed savings. For a sensitivity check compare each P against the immediately preceding E. Report first minus second following E to expose possible carryover. A nonpositive sum against preceding E withholds the combined recommendation. A stable contrast cannot exclude nonlinear drift.
* **Magnitude** is secondary. Test 6% separately on document and w02 elapsed time, roughly half the earlier dense estimate. Use the positive rule on 94E − 100P with the original control veto and 100 times the original control floor. This is 100 times the margin over a 6% saving. At E=100 s and P=94 s the margin is zero and fails the strict test. The earlier 11.58% is a comparison point only. Matching or exceeding it on this sample cannot establish equivalence across workloads.
* **Breadth** tests w02 and the sum of the other fifteen window clocks separately. Apply the same contrasts to every individual window. Claim uniform improvement only if all sixteen qualify. Windows are dependent and these measurements do not multiply the document sample size.

## Memory, retirement and failure

Sample synchronized current allocated, active and reserved bytes before each request, inside the binding, after any disposal and after request scope exit. Retain independent inference peaks. [WP-0091](../WP-0091/README.md#which-bytes-remain) defines the disjoint partition by native stream and pool. For U distinct capture handles and B graph sets, that run observed 34U + 24B MiB extra reservation. Holding the stream while charging one capture per document predicts 226 MiB for eight measured P documents and 250 MiB after the separate diagnostic set. Different shapes or allocator reuse can falsify these predictions. They are separate from the within-set test.

For exact stability require identical current total and pool-tagged reservations at entry and exit of each retained window after acquisition, compared with exit of that set's first window. Check all 120 measured and 31 diagnostic windows after acquisition, zero eager and inter-window reservation deltas, zero request allocation retries and 72 tracked objects alive while resident, zero after disposal. Charge acquisition separately. A nonzero change with new ordinary storage merits a different explanation from fresh graph pools. A flat sum cannot rule out offsetting changes in individual blocks. This test covers Torch counters, excluding driver-only storage.

The [reader](report.py) combines timing, preceding-E sensitivity and stability only after complete eligibility. A missing request, failed stock or byte check, reference or binding drift, incomplete join, guard breach or unverified device return withholds qualification. Preserve all attempts. [Assignment](../../coordination/WP-0092/assignment.md) and [resource bounds](../../coordination/WP-0092/plan.md) cover one serial run. The decision cannot authorize deployment, a larger graph or a follow-up.

## Offline checks

At the repository root run `python3 -I -B docs/research/WP-0092/check.py` with CPython 3.12. This exercises earlier outputs, join clocks, invalid records, retention, restoration, control vetoes and the strict percentage boundary. After publication `python3 -I -B docs/research/WP-0092/report.py --brief` verifies the seals and reconstructs the results without loading the model.
