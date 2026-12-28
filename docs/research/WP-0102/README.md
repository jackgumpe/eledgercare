# Which synchronization changes could make prediction pay?

**Start with the checked host position if its value cannot change.** This is the smallest experiment that directly targets the measured predictive path. It might recover very little. A faster two-row operation would still need to beat serial decoding on complete requests. This study compares designs using source and CPU examples. No new OCR or device timing took place. The design, systems and discovery authors favor testing host reuse first subject to safety. The discovery author would reject it if an injected mutation escapes. Fable favors a serial control before removal. We keep that disagreement visible.

The current [Linux verifier](../WP-0100/transaction.py) reads the same device position at entry and after each of two attention rows in twelve layers. The [caller](../WP-0101/probe.py) has already checked that value. Other waits have different jobs. The expert loop learns which experts to run. The generator learns which token to publish. Eliminating, moving and combining those waits have different risks.

| Difficulty | Candidate | What changes | Earliest reason to drop it |
| --- | --- | --- | --- |
| Low | Checked host position | Keep the integer already checked at the call site | Unproven immutability or the wait merely moves |
| Low | Early host lookup | Use the streamed prefix before the scalar check | Too little queued work or lookup cost to hide |
| Medium | Deferred validation | Save per-use values on the device and validate once | A fault can escape before the consolidated check |
| Medium | Paired expert counts | Return both routing records together, keep loops separate | Delay to first expert eats the saved return |
| Medium to high | Fixed graph replay | Reissue an eligible segment with one host submission | Capture, copies and disposal erase the gain |
| High | Device expert dispatch | Resolve selected experts without a host round trip | Dispatch changes ordering, numerical results or memory cost |
| Very high | Joint decision read | Privately compute both guarded choices and return them together | An observable branch effect or an expensive discarded head |

Difficulty ranks implementation and proof burden. The ordering makes no claim about speed. The comparison below keeps the [earlier contract and evidence](../WP-0101/findings.md) at `d1929b2dded6cd6acc4e303424b4123cfc6bf819`, including the [state argument](../../coordination/WP-0100/plan.md), [stopping and budget amendment](../WP-0097/amendment.md), [causal rule](../WP-0101/oracle.md) and [paired clocks](../../coordination/WP-0101/summary.json).

## Which wait would make a difference?

From [WP-0101](../WP-0101/findings.md), timing used complete requests, including rendering, setup, capture, guards, fallback, branch management and synchronized cleanup. The median paired increases were 11.45% on short and 10.91% on dense. For a break-even budget use the **mean signed time gap**, the sum of predictive minus serial nanoseconds divided by pair count. That is how much a change must save per request on average to tie the total. It is a different question from winning every pair.

Let $D$ be the post-prompt serial choices including stop. For one predictive request let $B$ be guesses, $H$ hits, $X=B-H$ discarded guesses including a first-row stop, and $S$ abstentions. These are disjoint rounds. A hit covers two choices, any other round one. Thus $D=S+B+H$, rounds are $D-H$, and rows per layer are $D+X$. The original first choice and prompt are outside these counts.

| Synthetic window | Pairs | Mean gap $G$ | $D$ | $S$ | $B$ | $H$ | $X$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, pages 25–27 | 4 | 844.804 ms | 210 | 100 | 73 | 37 | 36 |
| Dense, pages 4–6 | 2 | 13,111.974 ms | 2,878 | 571 | 1,326 | 981 | 345 |

Suppose a change saves a net $s$ milliseconds per affected occurrence on each arm and leaves everything else fixed. With counts $n_P$ on predictive and $n_A$ on serial, the new gap is

$$
G'=G-(n_P-n_A)s.
$$

This follows by subtracting $n_P s$ and $n_A s$ from the two request times before differencing. A positive count difference gives the table’s tie point $s=G/(n_P-n_A)$. Each row is a separate hypothesis. Do not add potential savings that overlap. If costs vary, use the actual difference in total savings between arms.

| Change applied in isolation | Net opportunities | Short ms each | Dense ms each |
| --- | ---: | ---: | ---: |
| Avoid repeated position reads | $25B$ | 0.463 | 0.396 |
| Save one expert-count return per routed layer per guess | $11B$ | 1.052 | 0.899 |
| Speed up an entire two-row attempt | $B$ | 11.573 | 9.888 |
| Remove one host decision return per hit | $H$ | 22.833 | 13.366 |
| Speed up a physical row equally on both paths | $X$ | 23.467 | 38.006 |

The direction can reverse. Saving 1 ms per **choice** equally leaves the absolute gap unchanged. Saving 1 ms per **round** on both sides widens the dense gap by 981 ms, since serial has 981 more rounds. Both requests still finish sooner. Keep absolute serial improvement as a useful result in its own right.

### Why an apparently slow read may save almost nothing

The [PyTorch tuning guide](https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html#avoid-unnecessary-cpu-gpu-synchronization) identifies a CUDA scalar read as a synchronization point. A duration inside that call includes time the GPU may need anyway. Consider an ordered queue. At host arrival let $w$ be remaining preceding GPU work, $r$ the additional blocking read service, $a$ independent host work required to submit the successor and $g$ its GPU duration, all in microseconds. Assume the successor still depends on the device work and no other dependencies change.

$$
T_{\rm read}=w+r+a+g,\qquad T_{\rm reuse}=\max(w,a)+g,\qquad
T_{\rm read}-T_{\rm reuse}=r+\min(w,a).
$$

With a read, submission waits. Without it, the host can prepare the next submission immediately, but the successor still starts only when both prerequisites are ready. Set $w=500$ and $r=10$. Both examples report a 510 µs read and 1,510 µs total. With $(a,g)=(500,500)$ the saving is 510 µs. With $(10,990)$ the saving is 20 µs. If each of the 33,150 dense reads sat in a separate, identical interval, the first would more than close the gap, the second would leave 12.449 seconds. These are deliberately constructed clocks. Actual waits share queues. The defensible measurement is the change through final synchronization, including any wait that reappears elsewhere.

The [earlier trace](../WP-0088/findings.md) located large gaps before the next submission and small expert-read brackets. The recorder also lengthened the traced interval by almost half. It studied a different decoder. Neither those brackets nor the number of calls alone measure savings here.

## What can move, and what must stay ordered?

### Reuse the checked integer or collect evidence later

[The design lead](order.md) identifies a value the host already knows. With $t$ emitted IDs and the 827-position prompt the pending input has zero-based position $p=827+t-1$. The wrapper checks that the supplied scalar and current cache length both equal $p$. Keep that check, the input ID check and the original tensor for device computation. Use the checked integer for comparisons inside the pair. For layer $i$ and row $j$ in $\{0,1\}$, a single append to the appropriate branch gives length $p+1+j$. The host and original comparisons are identical if the original scalar remains $p$ at every comparison. For example at $t=1919$, $p=2745$ and the two lengths must be 2,746 and 2,747.

Correct cache lengths alone do not prove immutability. The [CPU challenge](check.py) perturbs the scalar by one at each of 25 possible check sites in turn and restores it. The original read catches every fault. A host-only check or a saved reference to the same mutable storage misses every one. Saving the **value** at each use catches all 25. This is a constructed counterexample to unconditional equivalence. It does not show a mutation in the live path.

A fallback is to copy the values into private device slots in stream order and check one record before exposing the result. The original length checks still run. If one consolidated transfer replaces 25 returns, 24 fewer returns per guess must pay for the writes and the remaining transfer. A later failure could expose speculative work or occur after an invalid access. Use this only if the whole interval is safe to execute privately, the snapshots cannot be overwritten and delayed error detection is allowed. Otherwise retain the synchronous checks.

### Start lookup before the first scalar check

[The discovery investigator](overlap.md) would run a pure lookup from the already streamed prefix while earlier device work can still be pending. Hold the proposal privately. Revalidate the position, input and pending branch before using it. Suppress it on an already staged hit or a failed check. This changes no decision if the same prefix and policy are used and the tentative calculation is side-effect free. Using a prefix before the last actual correction arrives can pick the wrong draft.

[Opus’s source review](../../agent-reports/eld-owner-probe/WP-0102/005_2026-12-28_review_eld-owner-probe.md) narrows the remaining opportunity. The [native greedy choice](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1176-L1193) converts the argmax to a host integer before constructing the cached input. Work on that stream through the choice has already completed. The two subsequent scalar uploads are the remaining candidates for overlap on this path. Their remaining duration may be zero.

With lookup duration $a$ and a residual independent delay $w$, the maximum saving is $\min(a,w)$ per eligible opportunity before any extra overhead. A ready GPU leaves no overlap. This is a cheap test of the available time. [An earlier helper](../WP-0098/findings.md) returned in time on all 3,088 decisions without establishing any end-to-end win.

**Offline scale check.** The [replay](lookup.py) evaluated the unchanged CPU proposal on all 173 short and 1,897 dense round starts, including abstentions. All outputs matched. The first isolated Python launch failed to import the local checker before any sweep. After explicitly resolving its directory, [six timed sweeps per window](../../coordination/WP-0102/lookup.json) followed the [frozen plan](../../coordination/WP-0102/scale.md). Median summed wall times were 1.250 and 72.955 ms, with ranges 1.218–1.298 and 72.581–73.485 ms. Median summed thread times were 1.383 and 74.289 ms. The thread interval surrounds the wall interval and includes extra clock calls. These times are separate and must not be added.

At the replay medians, hiding every lookup could repay only about 0.15% and 0.56% of the corresponding request deficits. The study used CPython 3.12.3 here and 3.12.10 for live requests. A live lookup might differ and we did not measure wait overlap. Park this as a stand-alone way to catch serial unless the time scale changes.

### A middle option from the chair — return both expert lists together

In [the two-row operation](../WP-0100/transaction.py), both post-attention inputs exist before the first expert call. Under the [pinned configuration](../../../research/astra/sources/hf-config.json.txt) layers 1 through 11 each route six of 64 experts. In the single-rank [expert loop](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L825), the device computes a count vector and the host uses it to enumerate active experts. This is a real dependency. Simply skipping the read loses the schedule.

Instead, run each row’s gate separately at its original width. Return two ordered 64-entry vectors together, then run each row’s original expert loop, inverse permutation, weighting, reduction and shared expert in the original order. For row $j$ and expert $i$, let $C_{ji}$ be 1 if the expert is selected for the row and 0 otherwise. With distinct top-six indices, copying the matrix $C$ and taking row $j$ yields exactly the count vector for that row. The preserved per-row sort and inverse mapping attach results to the same positions. Summing the rows fails even with two experts. Assignments $(0,1)$ and $(1,0)$ have the same totals but reverse the outputs. [Offline checks](check.py) exercise all 144 pairs of ordered two-of-four choices and one six-of-64 case. These check routing labels only.

This requires the second gate to be pure and independent of the first expert loop. Check ties, precision, workspace aliasing, stream order, failure visibility and retained bytes before trusting a reordered call. The net opportunity is one fewer return in eleven layers per attempt, 14,586 on dense. The payload is still two vectors. Holding the first expert launch for the second gate, packing, possible stalls elsewhere or changed arithmetic could defeat it. Measure against separate reads with equal projections. Drop it if the full comparison loses or routing changes, even if there are fewer transfers.

### Change how the CPU submits work

Where a sequence is fixed, capture only that sequence for replay. One concrete candidate is the pair’s fixed-shape residual addition and post-attention normalization up to the two row slices. Preserve shapes, arithmetic, stream order and independent output lifetimes. Leave the changing cache, CPU checks and expert selection outside. Reusing a buffer before its consumer finishes can give the second step the wrong input. [PyTorch’s CUDA graph notes](https://docs.pytorch.org/docs/2.16/notes/cuda.html#cuda-graphs) explain the constraints, including stable addresses and exclusion of host scalar reads. These are design references. Qualify the installed 2.13 runtime separately.

For $N$ eligible replays per request, let $e$ and $r$ be the exposed times of the eager and replayed sequence, including copies and checks. Let $K$ cover all setup and disposal, in the same units. Under constant incremental costs, net saving is $N(e-r)-K$. Even saving 10 µs per use loses 2 ms after 800 uses with 10 ms setup. Establish graph safety and count launches, then test complete calls. [Router replay](../WP-0092/findings.md) already helped both paths. [Main projection replay](../WP-0094/findings.md) won in isolation without a resolved whole-request result. Neither measures this proposal.

### Move expert dispatch onto the device

A more ambitious alternative eliminates host enumeration. For the same six unique expert indices $e_j$ and weights $w_j$ at slots $j=0,\ldots,5$, the original output is the ordered reduction of $w_j E_{e_j}(x)$ plus the shared expert. Here $x$ is a single hidden row and $E_i$ denotes expert $i$. A device schedule could assign six slots from the selected indices, evaluating only active experts. It would have to return the six results to the original slot order before the identical weighting, reduction and cast. This is algebraically the same under pure expert functions and identical selected inputs. Reordering the floating-point sum, changing a matrix kernel or dropping the inverse permutation can change the result.

Test a retained single row and its exact routes first, then a two-row example sharing an expert, including a rejected second row. Reject on any changed choice, route or retained bytes. Charge dispatch, synchronization, weight layout and peak storage. Compare improved serial with improved prediction as well. If both save equally per processed row, the comparative count is just $11X$ removed routed-layer returns per request. This can still be valuable for absolute speed. WP-0088’s small local read brackets give little reason to assume a large win from the transfer alone.

### Combine two decisions while keeping their publication sequential

The [systems investigator](commit.md) proposes computing two guarded vocabulary choices privately, using the draft-extended prefix only for the second. The CPU receives the pair but publishes the second choice only after the first actually matches the draft and continuation is legal. The prefix proof requires preserving guard state, callback order, terminal behavior, original widths and fault isolation. At dense choice 1,919, ID 128828 was wrong. At 1,920 the same ID was correct on a new page. A token alone is an unsafe key for the tentative state.

Under that contract the dense request could drop from 2,878 to 1,897 logical choice reads. It would compute 345 additional vocabulary projections for branches that never commit. It also delays the first callback and requires a different observer. Measure the exposed delay of the current feedback before engineering that change. Even free packing and discarded heads require 13.366 ms saved per dense hit for this lane to close the whole gap. If those costs are positive, the threshold rises.

## Why the first experiment is disputed

[Fable’s research memo](../../agent-reports/eld-fixture-fable/WP-0102/004_2026-12-28_research_eld-fixture-fable.md) gives two dense schedules with approximately the same request and read durations. At 0.020 ms of unavoidable read service, removing 25 reads saves just 0.500 ms per attempt if all wait moves downstream. At 0.3955 ms it saves about 9.888 ms, enough to approach a tie. The overlapping-work bound in that memo assumes 24 serially bracketed segments whose separate host and device times already overlap as far as possible inside each segment. It is not a measured bound on the decoder. An additional forced value inside a segment need not remove every opportunity for overlap.

Fable would first **add** a read after attention in each of 12 layers in serial. That is 34,536 extra reads on dense. The two constant-service examples predict roughly 0.69 s and 13.66 s of extra time with no other change. This is useful if we cannot yet modify the verifier safely. It cannot decide the main question without assuming transfer to a different schedule. In the queue model, let the serial host have only 10 µs of independent work and the predictive host 500 µs. With identical 500 µs preceding work and 10 µs read service, serial injection costs 20 µs but removal on predictive saves 510 µs. Even a small serial penalty can miss a valuable change. Require output checks for either intervention. Fable’s proposed 0.04 and 0.20 ms cutoffs remain hypotheses.

I favor a **direct paired removal** once immutability has been challenged. It measures the actual schedule of interest without transferring the cost from serial. If it recovers little, keep Fable’s more ambitious alternative, sharing work across both rows in attention or the experts. That changes compute shape and needs its own numerical experiment. The earlier fitted pair cost assumes unchanged serial costs. A different verifier, a filtered set of guesses or a perfect predictor need not keep that cost. In particular, selecting only high-yield suffix lengths changes which starts are eligible later.

## Smallest next experiment

1. **Source and CPU first.** Trace the position tensor and all aliases through the selected layer paths. Keep the original value check before use and every append-length assertion. In a diagnostic double mutate the input between checks, then restore it. Show that the original detects the mutation at the next check while an unprotected cached value can miss it. A clean final value is insufficient. Our constructed mutation is invisible to host reuse. Require an independent diagnostic that detects the injected mutation and a source argument excluding that write on the actual approved path. If a write can occur, the argument is incomplete or fail-fast detection of arbitrary writes is required, keep the synchronous checks. This is stricter than assuming matching outputs certify safety.
2. **Only after separate review and release.** Use the same stock startup, verified serial baselines, short and dense synthetic windows, guards, streams and one-follower proposal. Compare serial A, unchanged prediction P and host-position prediction C on complete requests. For each window first reproduce the two serial controls and full P and C audits. Keep all proposals, abstentions, misses, stops, callback order, raw and guarded score digests, hidden rows, sampled full-state checks, physical visits and cleanup. Fail on discrepancies. A broken serial control or resource failure makes timing inconclusive.
3. **Screen direction cheaply.** After the audits, run A–P–C then C–P–A per window with equal lighter observers. Time rendering through synchronized disposal. Include setup and any downstream wait. Report every triple, all failures and both within-triple differences $T_P-T_C$ and $T_A-T_C$ in milliseconds. Compare first-callback delay and memory separately. Saving time against P isolates the change. Only beating A demonstrates a predictive advantage on those calls. Include every scheduled request. No replacement of failed or incomplete triples.
4. **Decide.** If C beats P in both orders on both windows, repeat with stronger controls for variability before expanding. Mixed signs leave the direction unresolved. If C consistently costs at least as much, pursue shared row work or submission cost. Keep serial as the reference until C also beats A reproducibly. The fixed middle arm and two observations cannot settle drift or a population effect. Use balanced orders and larger independent documents before making a performance claim. Do not combine interventions in the first comparison.

### Clarifications from independent review

[Opus](../../agent-reports/eld-owner-probe/WP-0102/005_2026-12-28_review_eld-owner-probe.md) distinguishes one entry read, twelve reads before the second attention row and twelve after it. A serial injection cannot model the opportunity to submit the second row earlier. Check all 25 sites using independent snapshots in untimed audits and confirm detection of the injected corruption. Keep that extra instrumentation outside timing.

[Neon](../../agent-reports/eld-math-reviewer/WP-0102/006_2026-12-28_review_eld-math-reviewer.md) showed that Fable’s bound on recovered overlap requires the within-segment assumptions above. We reject it as a general bound. Both reviewers favor conditional direct removal and warn that small changes could lie within repeat variation. The example screen is an ordering sketch only. Before any separate live release, define the minimum meaningful fraction of the gap, establish measurement resolution and assess short and dense results separately. A flat or tiny result within repeat variation remains inconclusive. See [review reconciliation](../../coordination/WP-0102/verification.md) for the counterexample and limitations.

## Reproduction and custody

From the repository root with CPython 3.12, run the following offline. The first command rebuilds the previous study, including the proposal trace, decisions and checks. The second reads the pinned summary, validates all twelve timing receipts and raw clocks, checks the decision, row and hit counts, and runs the constructed queue and routing examples. The third reruns the CPU lookup with fresh clocks. These checks require no model weights or GPU.

```sh
python3 -I -B docs/research/WP-0101/recount.py | diff - docs/coordination/WP-0101/summary.json
python3 -I -B docs/research/WP-0102/check.py
python3 -I -B docs/research/WP-0102/lookup.py
```

[Assignment](../../coordination/WP-0102/assignment.md) · [Parent evidence](../../coordination/WP-0101/verification.md) · [Ledger](../../../INDEX.md#wp-0102--synchronization-choices-for-predictive-decoding). Original proposals are preserved as linked. The chair owns the comparisons, routing example, fixed replay example, queue calculation and experimental recommendation. The ledger records individual authors, independent reviews and publication identities. No live test or implementation is released.
