# Does checking the position once make prediction faster than serial decoding?

**Keep serial as the reference. Reopen real two-row computation.** In eight timed comparisons the changed predictor finished after serial every time. Its dense disadvantage cleared the predeclared variation threshold. The short disadvantage did not. Against the original predictor, reuse won four of four dense comparisons but recovered too little to establish a useful gain under our rule. The short result was mixed. No new speed claim or default follows.

## What changed?

A is the existing optimized serial Linux path. P adds the [one-follower predictor](../WP-0101/oracle.md). C makes one change to P. At the start of an attempt the generator has emitted $t$ IDs and the wrapper has already checked the zero-based position $p=827+t-1$. C uses that integer to check cache lengths instead of reading the same device scalar again at entry and after two attention calls in each of twelve layers. The two attention and expert evaluations still run separately. The exact [position argument, recovery proof, schedule and scoring rule](../../coordination/WP-0103/plan.md) and [pre-run clarification](../../coordination/WP-0103/pre-run.md) govern this test.

The [source audit](position.md) and [independent review](../../agent-reports/eld-owner-probe/WP-0103/002_2026-12-28_review_eld-owner-probe.md) found no writer on this path. Independent copies in diagnostic calls caught all 25 deliberately injected and restored site faults on CPU. A retained reference alone missed such faults. A temporary change between samples could still escape. The timed variant assumes an unchanged tensor, single issuer and the reviewed bindings. Preserve all checks when that premise cannot be established.

## Did the predictor preserve the output and state?

**Yes on the measured paths.** One warmed worker ran eight full audits before 24 lighter timed requests. All 32 passed, with zero failures, exclusions, replacements or unstarted requests. Each input is one synthetic three-page window. Every request matched the saved token IDs, streamed text digest and stop. In the full audits, the two serial controls, P and C also matched on raw and guarded score digests, hidden rows, guard history, refreshes and 17 short or 22 dense full-state checkpoints. The retained digests agree with [WP-0101](../../coordination/WP-0101/summary.json). P and C matched all seven short and ten dense sampled speculative states, including four later discards in each window. Lighter trials did not collect score or full-state digests.

| Per request | Short · pages 25–27 | Dense · pages 4–6 |
| --- | ---: | ---: |
| Serial decisions after first choice, including stop | 210 | 2,878 |
| No guess / attempt | 100 / 73 | 571 / 1,326 |
| Hit / discard | 37 / 36 | 981 / 345 |
| Predictive rounds / rows per layer | 173 / 246 | 1,897 / 3,223 |
| C audit values checked / C timed copies | 1,825 / 0 | 33,150 / 0 |

A hit covers two decisions, a discard consumes one decision and wastes one row. The final dense guess was discarded when the first row stopped. The predicted suffix, misses, recoveries, callbacks, guards and visit order all stayed fixed. Every C audit checked all 25 values per guess. Removing 33,150 scalar reads on dense leaves 345 extra processed rows per layer. The count alone cannot tell us how much time the reads cost.

## How large was the effect?

Duration in seconds covers rendering through synchronized disposal, including setup, transfers, selection, checks and recovery. Post-call verification is outside the clock. Each row below compares complete requests in execution order, with columns always labeled by arm. Positive savings favor C. No diagnostic durations enter the table.

| Window | Order | A serial | P original | C reuse | P − C | A − C |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Short | APC | 9.469 | 11.133 | 10.844 | +0.289 | −1.375 |
| Short | CPA | 9.415 | 10.831 | 10.726 | +0.106 | −1.311 |
| Short | ACP | 9.503 | 11.050 | 10.964 | +0.085 | −1.461 |
| Short | PCA | 10.515 | 11.232 | 11.617 | −0.385 | −1.102 |
| **Short total** | 4 each | **38.902** | **44.246** | **44.151** | **+0.095** | **−5.249** |
| Dense | APC | 129.500 | 139.331 | 137.121 | +2.211 | −7.620 |
| Dense | CPA | 128.967 | 142.272 | 137.863 | +4.409 | −8.896 |
| Dense | ACP | 126.127 | 140.362 | 139.712 | +0.650 | −13.584 |
| Dense | PCA | 125.829 | 140.508 | 139.384 | +1.123 | −13.555 |
| **Dense total** | 4 each | **510.424** | **562.472** | **554.079** | **+8.393** | **−43.655** |

Differences are calculated before rounding. The [frozen rule](scoring.py) asks for four wins, median saving strictly above repeat variation and at least a quarter of the earlier mean predictive delay against P. The practical floor against serial is zero. Variation is the largest of three ranges for the current comparator, historical comparator and current C. Four losses with a median magnitude strictly above variation mean slower. The following percentages are medians of four individual savings divided by the respective comparator times.

| Compared with | C wins | Median saving | Median % | Variation | Floor | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Short P | 3/4 | +0.096 s | +0.87% | 0.892 s | 0.211 s | Unresolved |
| Short A | 0/4 | −1.343 s | −14.22% | 1.945 s | 0 | Unresolved |
| Dense P | 4/4 | +1.667 s | +1.19% | 2.940 s | 3.278 s | Unresolved |
| Dense A | 0/4 | −11.225 s | −8.83% | 3.671 s | 0 | Slower |

The two dense middle savings are 1.123484 and 2.210598 s. Their midpoint is 1.667041 s, about 12.7% of the **previous** mean gap. The corresponding short fraction is 11.3%. Neither reaches 25%. Using the four current dense requests per arm, the **mean** saving against P was 2.098 s and the remaining mean deficit against A was 10.914 s. Medians answer the decision question. Means add across the whole batch and supply the budgets below.

First streamer entry occurred at median 572, 561 and 566 ms on short and 1,030, 1,045 and 1,036 ms on dense in A, P, C order. Prediction starts after that first choice. Timed Torch reservation peaks rose from 7,816 to 9,154 MiB across the sequence. The dense A times fell from 129.500 to 125.829 s, while C ranged from 137.121 to 139.712 s. Order balancing controls a linear slot trend in means. It cannot remove nonlinear drift, changing reservations, scheduling or heat. Four blocks on one worker offer neither a population estimate nor a guarantee about long documents. A wait may have moved downstream or the saved work may have been small. These clocks cannot distinguish those explanations or assign a duration to any scalar read.

## What would the ambitious designs have to do?

Jack asked to revisit them when the default disappoints. This result meets that condition. **Prioritize genuine two-row expert computation, with GPU-resident dispatch as a separate competing design.** The [earlier proposals and counterexamples](../WP-0102/README.md) at `b1daa7b1aa581714df24b7d8cbf09cbd14344314` still govern routing order, exactness and conditional commitment. Fable suggested shared work if the reads saved little. The source makes the expert block a useful first target. In [the verifier](checked.py) both normalized rows exist before the two expert calls, whereas the second attention row still needs the first row's cache update. Expert overlap and the time available to save remain unmeasured.

Let $D$ be serial decisions after the first choice, $B$ attempted pairs, $H$ hits and $X=B-H$ discarded guesses. For each window let $G$ be the mean C time minus the mean A time in milliseconds. Use the same four matched requests per arm, same guesses, same recovery, and include all new costs. Suppose a change saves $r$ ms on each physical row in both arms and an additional $s$ ms per attempt unique to prediction. A saves $Dr$. C saves $(D+X)r+Bs$. Subtraction gives the new gap

$$
G'=G-Xr-Bs.
$$

A tie requires $Bs+Xr=G$. This is a budget under fixed counts and additive **net** savings. If the new code changes shapes, hit rates, overlap or setup costs differently, use direct request measurements instead. For dense, $G=10{,}913.836$ ms, $B=1{,}326$ and $X=345$. With $r=0$, an 8 ms net saving per pair leaves 305.836 ms. With $r=1$ on both paths as well, the prediction becomes 39.164 ms faster in the illustration. Saving 1 ms per **round** on both paths would instead widen the gap by 981 ms since A has 981 more rounds. None of these is a measured component cost.

| Alternative in isolation | Opportunities to close C’s gap | Short ms each | Dense ms each | First objection to test |
| --- | ---: | ---: | ---: | --- |
| True two-row work in experts or attention | $B$ attempts | 17.975 | 8.231 | Width change alters bytes or shared work is too sparse |
| Return two expert lists together | $11B$ routed layer pairs | 1.634 | 0.748 | Delaying the first launch erases one saved return |
| GPU-resident dispatch improving both arms equally per routed row | $11X$ excess layer rows | 3.314 | 2.876 | Reduction order, packing or memory invalidates gains |
| Compute both choices privately, publish in sequence | $H$ hits | 35.465 | 11.125 | Wasted projections, guard state and early callback delay |

The four divisions of $G$ are alternatives. Do not add them or infer that any threshold is attainable. For joint choice, charge the wasted projections against the savings on hits. For GPU dispatch, measure improved serial too. A design that makes both arms faster can remain valuable despite little change in their difference. Starting from the original P, the corresponding per-attempt target before any position reuse is 18.301 ms short and 9.813 ms dense. Compare against both references so that the next design need not rely on an unresolved benefit.

### Smallest discriminating test

First find whether the two rows select common experts often enough for grouping to matter. The present attention and position evidence cannot answer this. Preserve original gate width and trace ordered expert IDs and weights in a separate diagnostic on the real attempted pairs, including misses. Each row selects six different experts out of 64 in each of 11 routed layers. For selected sets $U$ and $V$ the number of distinct routed experts is $12-|U\cap V|$ by inclusion and exclusion. With two common experts, grouping could reduce twelve separate expert calls to ten. With disjoint sets it saves none. Even full overlap leaves twelve row evaluations. This count says nothing about kernel count or speed. Keep the shared expert outside this count.

Then test one routed layer on a shared-expert pair, a disjoint pair and a rejected draft. Compare the existing [two separate calls](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L825) with grouping just the common experts by input row. Preserve each output’s row and original slot, ordered weighting and reduction, original dtype and the separate shared expert. Algebraic equivalence requires pure rowwise expert functions. A different floating-point kernel can still change bytes. Reject the exact variant at the first change to any route, weight, retained bytes or recovery. If overlap is rare, prioritize device-resident dispatch or a shared projection independent of overlap. A one-layer win could justify a whole-request comparison with matched serial controls. It cannot establish a decoder speedup.

Keep joint choice available if a future measurement identifies enough exposed decision delay. Paired returns are a useful control for the routing mechanism. Neither becomes an automatic next experiment. Confirm any eventual advantage on larger independent documents before generalizing beyond these two windows.

## Evidence and scope

The [release](../../coordination/WP-0103/release.json) at `a6f16d13c71751ceeacbf2745d8d9f606a947799` binds the [source](https://github.com/jackgumpe/eledgercare/tree/3d04e171beef454c8a579ab460a367835c4a65d3/docs/research/WP-0103), independent review, device and inputs. One NVIDIA GeForce RTX 5070 Ti, native Linux, pinned BF16 OCR checkpoint, one worker. The [return receipt](evidence/return.json) records clean retirement. No new model, weights, training, production change, longer document run or follow-on design has been released.

From the project root, standard-library Python 3.12 reconstructs the [raw records](evidence), [checks and timings](../../coordination/WP-0103/summary.json) and [budgets](../../coordination/WP-0103/budget.json). The replay checks all trial hashes, reconstructs the suffix walk with a separate ordered search, compares with the independent oracle and serial audits, and checks timings and release custody. The challenge changes only in-memory copies.

```sh
python3 -I -B docs/research/WP-0103/check.py
python3 -I -B docs/research/WP-0103/recount.py | diff - docs/coordination/WP-0103/summary.json
python3 -I -B docs/research/WP-0103/budget.py | diff - docs/coordination/WP-0103/budget.json
python3 -I -B docs/coordination/WP-0103/challenge.py
```
