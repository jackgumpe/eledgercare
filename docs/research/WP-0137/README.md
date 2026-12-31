# A liquid neuron can remember too well

**First CPU reference for Jack and the eLedgerCare research team** · [Frozen criteria](../../coordination/WP-0137/plan.md) · [Offline viewer](memory.html) · [State and gradient data](results.json) · [Spatial audit](geometry.md) · [How to reproduce](#replay-on-cpu)

Can the original six-stage update preserve a signal and still accept a correction? And does our reader actually provide unequal spatial samples to justify trying it in OCR? We implemented one and two connected neurons, varied their inputs and inspected the existing sampling paths. The numerical checks passed. **Defer the proposed irregular-distance OCR fit.** A strong feedback case preserved a distinction across 64 quiet inputs but resisted a weak correction in one direction. The inspected page reader supplies no qualifying line sampling map. The result is about these fixed examples. No reader was trained or run.

## Reconstructing the reference

The [previous derivation](../WP-0136/dynamics.md) follows the [authors' supervised TensorFlow cell](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L146-L169). We independently implemented that finite recurrence in [binary64](liquid137.py) and [96-digit Decimal](oracle137.py). We did not run TensorFlow or compare to its kernels. An observation is one vector, followed by six simultaneous updates. An input component receives an affine transform. Write h for the current state of one destination, v for its resting level and c and g for the old-state weight and leak conductance. Each incoming connection j has strength qⱼ and target Eⱼ. All levels have the same units. Coefficients c, g and qⱼ have common units.

    qⱼ = wⱼ σ(kⱼ(sⱼ − μⱼ)),       σ(z) = 1/(1 + exp(−z))
    h⁺ = (c h + g v + Σⱼ qⱼ Eⱼ) / (c + g + Σⱼ qⱼ)

Here w is a nonnegative weight, k the slope, μ the threshold and s the sensory or recurrent source. With c,g positive, every update is a convex average. At fixed finite parameters the starting state, resting level and incoming targets bound the coordinate by induction. A bound on the state leaves its derivative free to exceed one. The [protocol](../../coordination/WP-0137/plan.md) gives the full chain rule and error budgets.

**Refreshed** uses the previous state at each inner step, as in the pinned source. **Held** computes the recurrent gate from the entering state once per observation, retaining the dependence on that state. Both chain the old-state term at every step. A constant-rate control sets the recurrent slope to zero. A padding marker consumes no time. An actual zero input still activates gates.

### Could the wrong algorithm give the right answer?

Yes. With c = 1/2, g = 1, v = 0, a sensory gate of strength 1/4 toward −1 and recurrent strength σ(16h)/2 toward +1, every version below returns zero at entry state zero. At equilibrium the old-state partial derivative is 1/4. Differentiating the recurrent rate adds one times the sensitivity of its source. Starting from derivative 1, apply the indicated operation six times.

| Gate | Sensitivity update | Predicted and observed final sensitivity |
| --- | --- | ---: |
| Literal 1/4 | d ← d/4 | 1/4096 = 0.000244140625 |
| Entry held | d ← d/4 + 1 | 5461/4096 = 1.333251953125 |
| Refreshed | d ← 5d/4 | 15625/4096 = 3.814697265625 |

The [second hand check](../WP-0136/README.md#can-the-same-check-catch-a-wiring-mistake) starts a connected pair at (0,0). One source changes the rate into the second unit. Both coordinate orders passed.

| Two-state calculation | Expected and observed |
| --- | --- |
| First simultaneous update | (1/6, 1/6) |
| Next simultaneous update | (7/36, 10/39) |
| Transpose recurrent gates and targets | (1/3, 0) on the first update |
| Feed unit one's new value to unit two too early | The second coordinate becomes 3/13 instead of 1/6 |
| Reuse the entry rate | (7/36, 7/36) on the second update |

The last three rows are deliberately different computations. Their separation gives the test its value. The in-place error is reconstructed by feeding the premature source value to the other coordinate. The [test suite](test137.py) also checks parameter ranges, shape errors, permutation, resets, masks, common scaling and saturated derivatives.

## How much memory is useful?

Open [memory.html](memory.html) locally in a browser to compare both rules across the recorded cases. The viewer uses only the data saved during the CPU study.

We sent one input x of +1/16 or −1/16 from zero, then 64 observations of zero. The sensory strength is s = σ(4x)/2 toward −1 and the recurrent strength is r = σ(kh)/2 toward +1. All other constants match the scalar example. Positive x initially produces negative h. Define separation as the state following the negative pulse minus the state following the positive pulse at the same time. Large separation means the histories remain distinguishable. It says nothing about their usefulness for reading.

Then we supplied eight inputs of the opposite sign at each of two magnitudes, starting both branches from the same quiet endpoint. Count the first strict reversal relative to that endpoint at observation boundaries. The pair of counts below gives the positive initial input first and the negative initial input second.

| Slope k | Rule | After pulse | After 8 quiet | After 64 quiet | Weak reversal at 1/16 | Strong reversal at 4 |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 0 | Both | 0.041459 | 5.23 × 10⁻³¹ | 2.67 × 10⁻²³³ | 1, 1 | 1, 1 |
| 12 | Held | 0.041459 | 0.040589 | 0.075485 | 4, 1 | 1, 1 |
| 12 | Refreshed | 0.174397 | 0.101344 | 0.087770 | 1, 1 | 1, 1 |
| 16 | Held | 0.041459 | 0.239564 | 0.270902 | None in 8, 8 | 1, 1 |
| 16 | Refreshed | 0.267965 | 0.270902 | 0.270902 | None in 8, 2 | 1, 1 |

At slope 16 both rules eventually reached almost identical separation over this window. Refreshing got there sooner. In the direction that did switch under the weak input, refresh took two observations and held took eight. At slope 12 the refreshed cell retained some separation and accepted both weak corrections immediately. As [the source reviewer](../../agent-reports/eld-owner-probe/WP-0137/001_2026-12-31_review_eld-owner-probe.md) observed, a fast sign change may have little margin. The refreshed slope-12 state moved from −0.084760 to only +0.006219 after the positive pulse and quiet period. In the other direction it moved from +0.003011 to −0.090230. Comparisons across slopes also begin at different distances from zero. These levels are constructed probes. They give no estimate of a best OCR parameter.

**Why the slopes behave differently.** At zero input the equilibrium h = 0 has one-step refreshed slope 1/4 + k/16. This gives contraction at k = 0, unit linear slope at 12 and local expansion at 16. With k = 0 the quiet signal shrinks by 1/4096 each observation. We separately checked its tiny tail against the exact powers of two. A 96-digit sum can round away such a small residual during cancellation, so the absolute tolerance alone could not establish relative accuracy in that tail. At k = 12 the linear term is inconclusive. Expanding the sigmoid at zero gives h⁺ − h = −3h²/4 + O(h³) for one refreshed step, a local downward drift on both sides. The observed refreshed endpoints after 64 quiet observations were −0.084760 and +0.003011. A single separation figure hides that asymmetry.

### Why one weak correction cannot get through

This is a post-run explanation. Both slope-16 rules finished near −0.171807 after the positive pulse and quiet period. Under a new x = −1/16 the sensory strength s exceeds 0.218. Whenever the recurrent source is at most −0.1, r ≤ σ(−1.6)/2 < 0.085. Holding r fixed, the update increases with h. Holding h fixed within the invariant interval [−1,1], it is nondecreasing in r because the target is +1. At h = −0.1 the numerator of h⁺ − h after multiplication by the positive denominator satisfies

    r − s − (1 + s + r)h = 1.1r − 0.9s + 0.1
                         < 1.1(0.085) − 0.9(0.218) + 0.1 = −0.0027.

Thus [−1,−0.1] stays invariant under these particular weak inputs. This holds for refreshed steps and for a rate computed at entry to each observation. Eight unsuccessful observations were measured. Induction extends the sign result for unchanged inputs and parameters in real arithmetic. A stronger input changes the premise and switched both histories immediately. No claim about trained text, other feedback settings or all liquid networks follows.

## Is numerical agreement the same as solving the differential equation?

The [nonzero example](../WP-0136/dynamics.md#clock-and-decisive-hand-check) gave 0.000064 after six stages, versus 0.2 after one and 0.046656 if we insert another factor of six in c. It checks the discrete rule. The next test keeps a physical interval fixed as we subdivide it.

Choose total time 1, capacitance C = 2 and K equal steps, giving c = CK. From initial state 1 with equal opposing drives and total conductance 2, the exact continuous endpoint is exp(−1). The matched finite result is (K/(K+1))ᴷ. Leaving c at 12 produces (6/7)ᴷ and changes the modeled duration. Separately use the slope-16 cell, start 0.3 and x = 0.125. A classical fourth-order Runge–Kutta calculation of the continuous balance at 512 and 1024 steps gave 0.179358358206895 and 0.179358358206892. The agreement between resolutions is a diagnostic. It gives no certified error bound.

| Stages | Matched cancellation | Unchanged c | Nonlinear result | Nonlinear absolute error vs 1024 |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 0.396569 | 0.396569 | 0.185354 | 0.0059955 |
| 24 | 0.375413 | 0.024733 | 0.180944 | 0.0015855 |
| 96 | 0.369787 | 0.000000374 | 0.179761 | 0.0004023 |
| 768 | 0.368119 | 3.84 × 10⁻⁵² | 0.179409 | 0.0000505 |

The 768-step matched examples use c = 1536. This exceeds the upstream training code's [upper limit of 1000](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L44-L45) when [clipping is applied](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L237-L243). That row tests refinement of the mathematics outside the clipped range.

Agreement between two implementations of a six-step rule can coexist with appreciable integration error. A future change in step count should control duration. These examples give no accuracy guarantee for stiff or trained networks.

## What the numerical checks established

All nine unit tests passed. Across 86 traces the largest scaled difference in 10,909 scalar states was 9.44 × 10⁻¹⁶. No state exceeded the hull of its admissible levels, including the fixed stress cases with sensory gate arguments reaching ±2000 and c as small as 10⁻⁶. Recurrent arguments stayed within ±16. The shared gate computation saw saturation on the sensory side only. At these extremes a binary64 derivative can round to zero. The state and absolute hull budgets were each 2 × 10⁻¹². Hand values were checked to 2 × 10⁻¹³.

We checked 50 scalars in the asymmetric case across two outputs and two modes, plus the three equilibrium sensitivities. This gives 203 derivative comparisons at each scale. For a scalar a the perturbation is the listed factor times max(1, |a|). We report absolute difference divided by max(1, |reference|). The Decimal states and centered quotients are rounded to binary64 for comparison. The last three rows use the analytic derivative as reference.

| Comparison | Factor | Maximum scaled error | Decision |
| --- | ---: | ---: | --- |
| Analytic vs Decimal quotient | 10⁻²⁰ | 1.11 × 10⁻¹⁶ | Within 10⁻¹⁰ |
| Binary64 quotient vs analytic | 2⁻¹² | 1.70 × 10⁻⁵ | Diagnostic only |
| Binary64 quotient vs analytic | 2⁻¹⁶ | 6.62 × 10⁻⁸ | Within 2 × 10⁻⁶ |
| Binary64 quotient vs analytic | 2⁻²⁰ | 2.48 × 10⁻¹⁰ | Within 2 × 10⁻⁶ |

The coarsest perturbation exceeds the budget applied to the two finer scales. Its diagnostic role was fixed before execution. Curvature can bias a centered quotient even in exact arithmetic. The smaller discrepancies as we reduce the step fit that explanation here. These results supply no general bound on long-range gradients. As [the mathematics reviewer](../../agent-reports/eld-math-reviewer/WP-0137/002_2026-12-31_review_eld-math-reviewer.md) emphasizes, the mask and stress cases are separate checks outside the 203 derivatives. The two programs agree on the declared inputs. Their behavior for empty sequences and unknown model fields differs.

## Does the reader measure uneven distances?

[The independent audit](geometry.md) traced 25 pinned files. The current Baidu page path [resizes each page to fit and pads it](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L561) to 1024 × 1024 pixels. A pitch of 64 padded pixels can span different lengths on different original pages. It remains uniform within each resized page. The initial 64 × 64 patch grid becomes 16 × 16 spatial positions plus marker tokens. Immediate horizontal spacing acts on token scores. Neither provides the ordered 128 source intervals of a line that the [proposed comparison](../WP-0135/protocol.md#what-reaches-the-learner) needs.

The retired line path also illustrates a trap. Of all resized integer widths from 1 to 4096 pixels, only 509 through 512 give 128 stride-four frames. Assume ink in every bin. At 509 pixels a single short end bin makes the longest interval four times the shortest. At 510 pixels the ratio is two. All complete bins still have identical width at constant height. A threshold of 1.5 can be crossed by clipping alone. The [controls](geometry.json) include nine constructed cases alongside three invalid inputs.

Before spending a training run, identify a real transform that preserves source positions and fractional boundaries. Measure each interval's length in local line heights across ink without using text labels. Keep all 128 lines per development family and gap, count invalid maps as failures and report cases driven by the terminal cell. The proposed screen requires a ratio of at least 1.5 between two ink-bearing cells on at least 103 of 128 lines in **each** group. No such map was available. The screen is unmeasured. There is no observed zero or success rate.

**Decision.** Keep these CPU checks as regression cases. Defer the irregular-distance experiment until we can inspect that map. Even a passing map would only justify a separate study against simpler controls. Nothing here measures recognition accuracy, training stability, latency or the 16 GB memory target.

## Replay on CPU

From the research checkout at [the evidence revision](https://github.com/jackgumpe/eledgercare/tree/f6e2b363020bac34cc2ad0242d44e855e5bf80fa/docs/research/WP-0137), use CPython 3.12.3 on Linux with the standard library. The [combined source](https://github.com/jackgumpe/eledgercare/tree/a8f5c17a37a34e4bb02e018ca74a010670c12e40/docs/research/WP-0137) was frozen before the run. The last command recomputes and byte-compares both JSON files without updating either. Different math libraries can differ at the last bit.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1
python3 -I -B docs/research/WP-0137/test137.py
python3 -I -B docs/research/WP-0137/oracle137.py
python3 -I -B docs/research/WP-0137/geometry137.py
python3 -I -B docs/research/WP-0137/study137.py verify
```

The coordinator authored the binary64 code, controls and interpretation. The independent Decimal comparator is by eld-rd-carbon. The spatial audit is by eld-field-geometry. The [assignment](../../coordination/WP-0137/assignment.md) identifies the separate reviewers. These runs used no learned weights, GPU or document data.
