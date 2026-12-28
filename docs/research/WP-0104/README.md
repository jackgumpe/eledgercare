# Where can a two-row decoder actually save time?

> [Final decision after independent review](../../coordination/WP-0104/decision.md) · The first priority is fixed feed-forward pairing, with disjoint GPU dispatch and matched expert grouping as rivals. History conversion moves to later long-context work after reviewing trace scale and observer requirements.

**Give three different mechanisms a fair first comparison.** Test the fixed feed-forward network that both rows always use, compare host and GPU scheduling on rows with no common experts, and compare nearby singleton calls with batching where experts coincide. Include a long-history challenger and a separate question about when to speculate. A single overlap count cannot select a winner. The alternatives below have different predictions even on the same inputs.

[WP-0103](../WP-0103/findings.md) observed all eight complete matched comparisons favoring serial decoding. The dense loss cleared the variation screen. The short result was unresolved. The prior test isolated a single position change and missed its practical target. That is evidence about that intervention. It cannot establish that choosing one design caused the shortfall, or that combining changes will improve it.

### Baselines, dimension and contract

A is optimized Linux serial. P adds a suffix guess and verifies the current and tentative rows. C changes P by reusing an already checked position. Its gain over P was unresolved, so retain both. These are full request means in seconds across four matched triples on each of two synthetic three-page windows. The [recount](../WP-0103/recount.py), [scope and frozen rules](../../coordination/WP-0103/plan.md), [state contract](../../coordination/WP-0100/plan.md) and [decision rule](../WP-0101/oracle.md) at `b76ed94986a86f0ba99654179a5bfe48362c5792` remain in force.

| Input | A | P | C | C minus A | Net saving per attempted pair to tie A, from P / C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short, pages 25–27 | 9.725 | 11.061 | 11.038 | 1.312 | 18.301 / 17.975 ms |
| Dense, pages 4–6 | 127.606 | 140.618 | 138.520 | 10.914 | 9.813 / 8.231 ms |

For each request $D$ counts decisions after the first choice through stop, $B$ attempts, $H$ hits and $X=B-H$ discards, including a first-row stop. A hit advances two choices and a discard pays for one extra physical row. Rounds are $D-H$ and physical rows per layer $D+X$. Short has $(D,B,H,X)=(210,73,37,36)$, dense $(2878,1326,981,345)$. Divide each mean time gap by $B$ for the last column. This assumes only attempts improve, no setup difference and fixed proposals. If A improves as well, subtract its saving from the predictor saving.

The [two-row path](../WP-0103/checked.py) already pairs normalization and residual work. At each layer, row one still needs the first row's appended cache. **After attention both inputs to the feed-forward network are available together.** In 11 of 12 layers a [gate](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L553-L627) chooses six distinct experts per row from 64. The always-used shared network is independent of those choices. Saved attention routes are different data from these expert assignments. Their intersection has never been measured here.

## The branches

| Family | Competing implementations | Distinguishing observation | First failure to look for |
| --- | --- | --- | --- |
| [Fixed work](independent.md) | Pair the dense and always-used shared networks, or pair only query, key and value projections before attention | Equal work opportunity even when no expert matches. Compare both against separate calls with the same split and copy costs | Different intermediate bytes, layout or accidental prefill |
| [History](independent.md) | Convert the common key and value prefix once per layer, then append just the new position. Compare with both ordinary conversion and a layout-only control | The opportunity grows with history length, unlike a fixed projection | Hidden contiguous copy, changed stride or a rejected tail affecting the retained row |
| [Routed work](grouping.md) | Place identical experts next to each other at width one, batch only common experts at width two, or share weight tiles across two independent accumulators | A gain from adjacency suggests locality. Additional gain from batching at fixed order suggests fewer calls or tile reuse | Slot swap, changed dot products, packing, or register pressure |
| [Dispatch](device.md) | Return paired counts, dispatch a fixed GPU grid by original slot, or schedule by expert with a private table for both rows | A useful twelve-slot grid can help with zero overlap. An expert-indexed grid must repay its extra scheduling | Delayed first expert, stale slot, scratch or improved serial erasing the relative gain |
| [Admission](selection.md) | Attempt every eligible guess, require stronger suffix evidence, or abstain | Replay the entire causal path. Cross the policy with a cheaper pair implementation | A lower discard count also removes useful hits and changes later starts |
| [Commitment](../WP-0102/commit.md) | Keep serial decisions or compute two guarded choices privately and publish in order | Worth reopening if decision feedback is still exposed after faster body computation | Unused vocabulary projections, late first delivery, wrong guard state or leaked callback |

These families are independent questions, with some mutually exclusive mechanisms. The first four proposals are developed in the linked native investigators’ memos. The chair owns the admission replay and comparison. The commitment design comes from the earlier systems study and has a different proof obligation.

### Which branches can help with disjoint routes?

The [discovery investigator](independent.md) puts fixed feed-forward computation first. For dimension 1,280, the three BF16 matrices of the dense first layer and eleven shared networks represent $2\cdot3\cdot1280(6848+11\cdot1792)=203{,}980{,}800$ logical bytes per complete read. The two shared experts form one wider network. Pairing both rows could avoid a second weight read. Pairing the three input projections gives $117{,}964{,}800$ ideal bytes. In both cases the original two attention calls, gate width, individual outputs and rollback must survive.

The history design instead avoids an ideal $184{,}320n$ bytes from repeated conversion across all twelve layers, where $n=827+t$ is the history length after appending the first row at a start with $t$ emitted IDs. The coefficient counts two histories, 1,280 components and a two-byte read plus four-byte write per component per layer. It first exceeds the fixed network figure at $n=1107$. That happens on **1,247 of 1,326 dense attempts and none of 73 short ones**. This is a reason to sample early and late. It is no measured time or memory traffic advantage. A cache hit, a scratch copy or the conversion implementation could reverse the ranking. [Source for conversion](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L455-L481).

The [systems investigator](device.md) instead starts with GPU scheduling on disjoint rows. Use the same gate IDs, weights and intermediate shapes. Compare two six-slot grids against one twelve-slot grid per stage. Test the six-slot serial path too. With common net saving $a$ ms per routed row per layer and an additional $s$ ms per routed pair per layer, the change in the predictor's gap $G$ in ms is

$$
G'=G-11(Xa+Bs).
$$

The predictor saves on $11(D+X)$ routed rows, serial on $11D$. Only the excess survives subtraction, plus any benefit exclusive to the $11B$ pairs. For dense C with illustrative $a=0.2$ and $s=0.6$, the gap remains 1,403 ms. If the expert grid further saves 0.1 ms per common expert and costs 0.1 ms per routed pair, it loses by 2,862 ms at zero overlap but leads by 55 ms at two common experts on average. Starting from P the latter still loses by 2,043 ms. The 55 ms hypothetical advantage is far below the historical variation. Measure all extra setup, fences and teardown.

### Would high overlap settle the choice?

**No.** The [grouping investigator](grouping.md) favors testing adjacent singletons versus selective batching. With $m$ common experts, the two sets have $12-m$ distinct members. Each group needs its own result for each participating row. At $m=6$ one can issue six paired calls but must still compute twelve row outputs. In each row keep the actual ordered gate slots, FP32 weights, rounding and final reduction. A slot label $6j+s$ records row $j$ and original slot $s$. A bijective sort and inverse preserve those destinations. Grouping solely by ID loses them. Replacing a discarded draft's answer with the retained row's answer can hide a numerical failure, and the opposite swap corrupts the retained result.

[Fable's original memo](../../agent-reports/eld-fixture-fable/WP-0104/004_2026-12-28_research_eld-fixture-fable.md) models one routed row as $a+6c$ ms of exposed time. Here $a$ is fixed dispatch work and $c$ the cost of one expert call. A pair-only grouping intervention replaces two calls by one costing exactly $c$ per common expert, leaving fixed dispatch unchanged. A rival combines two fixed dispatches into one while leaving all twelve calls. Assume zero extra costs for the example. If every routed pair has two common experts, each of the following hypothetical systems fits the same 1.2 ms per-row subtotal and identical old totals by giving other work the same residual.

| Fixed $a$, per-call $c$ in ms | Grouping saves $2c$ per routed pair | Combined dispatch saves $a$ | Preferred in model |
| --- | ---: | ---: | --- |
| 0.12, 0.18 | 0.36 | 0.12 | Grouping |
| 0.96, 0.04 | 0.08 | 0.96 | Dispatch |

These are counterexamples to choosing by overlap alone. Neither assigns real durations to the gate, the count return or an expert. **Two qualifications change how we use Fable's recommendation.**

1. Under a uniform additive cost, if the batched call costs at least one singleton and savings come only from shared calls, the possible total saving is at most $11B\bar m c$ for average overlap $\bar m$. Serial imposes $c\le T_A/(66D)$ and the predictor itself $c\le T_C/[66(D+X)]$ if the cost is common. Requiring enough saving to tie the observed gap gives necessary mean overlap of 1.114 dense and 2.329 short from the serial constraint. The predictor constraint tightens those to 1.149 and 2.404. The [grouping memo](grouping.md) obtains that second constraint by assigning even the entire predictor duration to the expert calls. Positive overhead tightens it further. At a uniform random independent six-of-64 draw, expected overlap is $6(6/64)=0.5625$. Real routes need not be uniform or independent. Variable costs, caching or different kernel behavior break the bound. A low average cannot by itself eliminate the broader family.
2. The memo's zero-overlap equality between grouping and combined dispatch is not implied by its separate savings formulas. With zero overhead its grouping saves zero at $m=0$, while combined dispatch saves $a$. They coincide only with an additional matching control. Keep counts and packing identical **within** each batching contrast. At each fixed overlap compare separate and grouped schedules on the very same pair. Use two distinct input rows even at full overlap. Duplicating a row can hide a slot swap. Vary routing labels in controlled replays, keep the distribution of expert IDs balanced and verify on actual routes too. A difference between disjoint and fully shared calls alone can include weight locality, packing or input effects. Do not subtract the same overhead twice or use one layer's null result to veto every layer.

Fable favors the dispatch control first. That tests a dependency which survives disjoint routes. The [actual code](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L750-L824) has a count transfer to CPU and a Python expert loop. Pairing those returns by itself does not remove every fixed cost in the example. Apply the improved serial comparison above to any device scheme covering singles as well. The earlier exact observations cover tested paths only. Width one alone cannot establish exactness.

### What if we change which pairs we attempt?

The [chair's independent replay](selection.md) reproduces the original proposal trace and evaluates seven minimum suffix lengths on each saved stream. No timing was inferred from the hit rate. Requiring six matching IDs instead of two on dense reduces attempts from 1,326 to 715, hits from 981 to 654 and discards from 345 to 61. Increasing the minimum again to seven **raises** discards to 145. The six-ID rule visits 132 attempted positions absent from the original attempt set. Replay from the actual prefix at every start.

Under a constant incremental cost per attempt and constant saving per hit calibrated to the previous means, none of the seven cutoffs beats serial alone. Even the optimistic dense six-ID case leaves at least 341 ms from C. That conditional margin changes sign in two individual triple fits. A second cost law, charging less on long suffixes and more on short ones, preserves exactly the old means yet reverses the answer. [Derivation, boundary cases and all counts](selection.md). This makes admission a useful partner to the compute branches. A cheaper pair may favor a more permissive policy.

## How to compare combinations without assuming additive gains

Use four cells with measured times $T_{00}$ for a common control, $T_{10}$ and $T_{01}$ for either change alone and $T_{11}$ for both on the same input. The interaction in ms is
$$
I=T_{11}-T_{10}-T_{01}+T_{00}.
$$
By rearrangement, the joint saving equals the sum of the two isolated savings minus $I$. At 100, 94, 96 and 101 ms, the two apparent gains total 10 ms but $I=11$ ms and the combination loses one. A negative $I$ would mean the joint gain exceeded the sum. Preserve all four observations and the changed proposal paths when a policy moves starts.

- **Cross** fixed feed-forward pairing with either routed schedule. Preserve the original single addition of the shared output. The two mechanisms touch distinct weights and can still compete for scratch and bandwidth.
- **Cross** the winning eligible schedule with the broad and selective admission rules. Here the interaction includes a change in attempted work. Recompute each walk and charge lookup, abstention and recovery.
- **Nest** expert-indexed tile reuse inside device dispatch. Compare against slot dispatch and keep both serial controls. Adding savings from two schemes that both remove the same host return is invalid.
- **Keep separate** paired input projections and shared history until their individual layout and attention boundaries pass. Joint token decisions require a new callback experiment. The earlier [guard counterexample](../WP-0102/commit.md) shows how the same ID on consecutive starts can refer to different legal states.

## External precedents and limits

NVIDIA's [CUTLASS grouped scheduler documentation](https://docs.nvidia.com/cutlass/4.3.0/media/docs/cpp/grouped_scheduler.html#scheduler-modes) describes device scheduling and host precomputation for many matrix problems. It supports investigating both schedules. It gives no local one- or two-row result. [PyTorch's numerical accuracy note](https://docs.pytorch.org/docs/main/notes/numerical_accuracy.html#batched-computations-or-slice-computations) explains why computing a batch may yield different bits from computing its slices. The proposed byte checks are essential.

[Xie and colleagues](https://arxiv.org/abs/2607.12696) study choosing drafts using predicted expert activation cost. That motivates separating admission from verifier execution. Our replay uses only existing prefix IDs. [McDanel and colleagues](https://arxiv.org/abs/2602.16052) investigate a budget that can drop experts. Omitting an expert changes the target computation and belongs to a separately scoped quality study. No performance result in either paper transfers to this OCR workload.

## Smallest test that can change the decision

**Proposed first comparison, pending a separate execution decision.** Share one set of diagnostic inputs across rivals so a single preferred implementation cannot determine the outcome.

1. **Capture before choosing.** Collect actual gate IDs, ordered weights and shape information for every attempted routed layer on both windows, including rejected drafts. Preserve starts, hits and stops. Sample the same early and late layer inputs for controlled replays. Track the selective policy separately. Do not treat attention indices as expert IDs. Resolve capture overhead outside timing and keep immutable controls.
2. **Run competing checks on the same material.** Compare fixed feed-forward pairing with its two singleton calls, and the ordinary, layout-only and shared-prefix conversions early and late. At one routed layer compare native order, both gates followed by two returns, paired counts, adjacent singletons and matched selective batching. Include disjoint, two-common and fully common expert choices, a rejected draft, swapped slots, poisoned tails and repeat controls. Test the GPU slot grid against two singleton grids on the same disjoint inputs as the ambitious independent challenger. A lost byte stops that implementation. A failed control invalidates its comparison.
3. **Branch on evidence.** If only adjacency works, keep the original width. If fixed pairing wins when routes differ, prioritize fixed work. If history savings grow with context, extend that comparison to longer prefixes. If slot dispatch improves both arms, keep the faster serial reference. If neither model predicts the observed costs, preserve the negative result and investigate where verification actually waits. Use the same-order control to quantify variation and reverse the order. Time setup through synchronized completion and retain missing or failed observations. Confirm any apparent segment lead on distinct layer inputs.
4. **Verify whole requests before recommending a default.** Freeze contenders, ordering, thresholds and held-out strata before seeing confirmation data. Retain the [warmed checks](../../coordination/WP-0103/plan.md), serial A and any improved serial, P, C and all four interaction cells for a selected combination. Compare by window. As a discovery screen require four matched wins over the relevant controls and median paired savings above the largest same-arm repeat range. Include all requests, entire cleanup, memory, first callback, miss and stop costs. A failed control or incomplete run precludes a timing decision. Any retained state, token, guard or ordering mismatch rejects the exact variant. A winner chosen from multiple candidates needs fresh balanced trials on longer independent documents before a speed claim. The two prior windows are discovery material.

## Reproduction and attribution

The three investigator memos and [Fable report](../../agent-reports/eld-fixture-fable/WP-0104/004_2026-12-28_research_eld-fixture-fable.md) remain as submitted. This synthesis and [causal policy replay](selection.md) are the chair's. The [assignment](../../coordination/WP-0104/assignment.md) and [ledger](../../../INDEX.md#wp-0104--competing-architectures-for-two-row-decoding) preserve roles. Run from the product root with Python 3.12 and no GPU or model.

```sh
python3 -I -B docs/research/WP-0103/recount.py | diff - docs/coordination/WP-0103/summary.json
python3 -I -B docs/research/WP-0103/budget.py | diff - docs/coordination/WP-0103/budget.json
python3 -I -B docs/research/WP-0104/check.py | diff - docs/coordination/WP-0104/checks.txt
```

The [checks](check.py) validate identities, logical work and conditional arithmetic. No routed choices, device times, kernel outputs or implementation of a new schedule have been collected in this study.
