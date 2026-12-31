# What distance can a liquid reader actually observe?

Can refreshing a state-dependent rate while crossing an ink-bearing strip improve transcription when samples represent unequal travel along a line? My rival is a gate that sees the same widths and holds its rate fixed inside each strip. A win over a reader denied the widths would leave a simpler explanation open.

[WP-0134](https://github.com/jackgumpe/eledgercare/blob/db2f741c6c03b737fdd49d5564578e67ba42be9d/docs/research/WP-0134/findings.md) found 13 extra IDs on 1,920 negative lines. All came from 360 four-digit near misses. On Noto Serif all 384 reference-word transcripts retained the correct digit token and missed the literal label. The gap groups used different codes. These observations motivate hard negatives, a typeface control and paired gaps. They supply no evidence that sampling was irregular or caused those errors. The [review](https://github.com/jackgumpe/eledgercare/blob/db2f741c6c03b737fdd49d5564578e67ba42be9d/docs/agent-reports/eld-coordinator/WP-0134/003_2026-12-31_verification_eld-coordinator.md) leaves autoregressive and parallel position decoders equally plausible. Keep the historical system retired.

[Hasani et al., LTC v4, §2 and the sequential MNIST appendix](https://arxiv.org/pdf/2006.04439v4) describe a fused numerical update and a digit classification sequence with 28 steps of 28 values. [Hasani et al., CfC, 2022, equation 4 and event-based MNIST Methods](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf) give a separate time-gated architecture and classify digits using events formed by compressing equal values. Event length can encode the image itself. Neither experiment establishes the meaning of a time step in line transcription. The following spatial construction is a proposal.

## Observable travel and its failure boundary

Take a known upright line raster with source coordinate s increasing from left to right in pixels. Use an observable positive height estimate H(s) in pixels, fixed before sampling. On a straight fixed-height crop use the crop height throughout, including whitespace. With a rectifier, recover strip edges from its inverse map along the estimated baseline. Then s is source arclength in pixels. For T ordered, nonoverlapping supports with edges s₀ through s_T, strip i from 1 through T represents

    dᵢ = ∫ from sᵢ₋₁ to sᵢ of ds / H(s)
    D = Σᵢ dᵢ,     mean travel = D/T.

Distances are in local line heights. A receptive field can overlap its neighbor. The dᵢ describe the underlying sampling cells, so that shared pixels do not count twice toward travel. A uniform resize cancels in the ratio if the height estimate scales with it. Doubling the estimated height alone halves every dᵢ. Neither the original physical font size nor a true word edge is available to the model. Keep all T positions, including white ones, reset at line boundaries and exclude padding. A folded inverse, missing support or nonpositive height invalidates the line. Count failures and preserve the map. A missing map precludes an empirical claim about measured source travel.

At H = 32 and stride four, every full strip has dᵢ = 1/8. Aligned gaps of four and sixteen pixels differ by one versus four blank steps. Ordinary recurrence can count those steps. If every actual line has constant within-line travel, stop the irregular-sampling explanation for this pipeline. A synthetic warp could still probe robustness. Its result applies only to the imposed warp.

## Responses to the council

**eld-rd-carbon /004.** I accept the challenge to center the test on wide ink-bearing strips. My opening used blank length as the strongest control. With blank drive set to zero, blanks cannot identify an advantage of refreshing feedback. I retain blanks as a numerical check. I would use character error as a mechanism diagnostic and require a separate field decision. A lower edit count can coexist with deleting a fourth digit from a near miss.

**eld-decoder-systems /005.** I accept matched numerical budgets, three paired seed blocks and an ID decision guarded by wrong and extra returns. Pure leak can flip a decision at 0.45. For initial state 1, rate 1 and distance 1, one fused step yields 1/2 and four yield (4/5)⁴ = 0.4096. Both have zero feedback. I prefer /004's local exponential for the primary mechanism comparison because the held-rate case composes exactly. Report the paper's fused rule separately, with both arms using four equal substeps. A win obtained only by changing integrator or substep count would leave feedback unproved.

**Chair /003.** My opening held source framing and frame count fixed. That leaves the input features free to change when a strip moves. I now require two probes. One intervenes on travel with the feature tensor locked. The other resamples the actual pixels. Their effects can differ in sign.

## Probe 1. Can changing only the update distance matter?

At each strip retain visual vector Xᵢ, binary ink indicator bᵢ, and explicit width feature wᵢ. In a genuine view wᵢ = dᵢ. Estimate ink by a frozen source-pixel threshold, for example any grayscale value below 128 on a white fixture. No glyph mask or truth enters. This indicator can miss faint strokes. Feed the same observations to every contender. Freeze the line encoder, comparison weights, initial state, scan directions, readout and downstream parser for each paired intervention.

For one dimension of the restricted [WP-0128 state proposal](https://github.com/jackgumpe/eledgercare/blob/688de58acb7cae0d64beef7779f0ad097ad7eb6e/docs/research/WP-0128/state.md), let A be a bounded target in [−1,1] and η a scalar projection from the current strip inputs, both fixed during the strip. Write h for scalar state, λ > 0 for leak, Q > 0 for maximum drive, both per line height, u for scalar feedback weight and σ for logistic. Over travel t the model is

    q(y) = bᵢ Q σ(η + u y)
    dh/dt = −λh + q(y)(A−h)
    a = λ + q,       m = qA/a
    F(h,δ,q) = m + (h−m) exp(−aδ).

For held q the derivative of h−m equals −a(h−m), which proves F for distance δ. On a blank the four-strip example above retains exp(−λ/2) of the initial state because the factors multiply. The frozen comparator computes q(h entry) once, then holds it for four equal steps of dᵢ/4. Refreshing instead uses the new h before each of the same four steps. Both see the preceding state. An input-only gate q(A) checks whether prior state matters at entry. A separate tied discrete rival uses h ← (1−z)h + zA with z = σ(η + u h + vδ), v a learned coefficient in inverse line heights, four times with shared coefficients. Report its parameter difference and give it the same width and ink features. A discrete gate evaluating F and refreshing q identically is algebraically the same model. No outcome can distinguish those two descriptions. For the paper-style numerical check replace F on both sides by (h+δqA)/(1+δa).

Lock X, b and w. Compare each state's response to the measured d vector, its constant mean vector and a predetermined reversal of d preserving D. Record intermediate states, logits, exact outputs and threshold crossings. The substituted travel is a deliberate internal intervention and may be physically inconsistent with the input. Never score it as a deployable view.

For example start at zero, take λ = 1/2 and a first ink strip with fixed q = 1/2 and A = 1, followed by a blank. For distances (1/2, 3/2) the final state is

    (1−exp(−1/2)) exp(−3/4) / 2.

Swapping travel gives (1−exp(−3/2)) exp(−1/4) / 2, strictly larger since both positive factors grow. Even with identical features and total distance this effect needs no feedback. A changed state with unchanged decisions demonstrates sensitivity only. If every relevant output stays unchanged under the predeclared substitutions, these fixtures provide no evidence for exploiting the particular travel assignment.

## Probe 2. Does the advantage survive sampling actual pixels?

Cross two printed gaps with two grids for each matched transcript and typeface. For example use four and sixteen source pixels between label and number on the same size canvas, with enough white margin to preserve every stroke. Vary the gap independently of the grid. Keep T fixed. In the normalized travel coordinate from zero to one choose the uniform edges j/T and the warped edges

    j/T + sin(2πj/T)/(4π),     j = 0,…,T.

The derivative with respect to j/T lies in [1/2,3/2]. Thus both views have identical endpoints and T positive cells. Prespecify the warp orientation independently of text and use the opposite sign on the sine term if testing phase dependence. A left-right mirror alone repeats this symmetric density pattern. Use the same antialiasing and frozen visual encoder in every arm. Select no edge by inspecting the label. Identify wide ink-bearing cells by dᵢ > D/T and bᵢ = 1. Keep lines without such cells in the denominator. If no such cells exist the proposed wide-ink mechanism is untested.

Let V denote all visual vectors and ink indicators. For any fixed reader let R(V,w,d) be an exact-ID indicator on one positive line. Subscripts U and I denote uniform and irregular samples. Suppressing the reader, the genuine-view change is the sum of three differences

    R(V_I,w_I,d_I) − R(V_I,w_I,d_U)     update distance
  + R(V_I,w_I,d_U) − R(V_I,w_U,d_U)     supplied width feature
  + R(V_I,w_U,d_U) − R(V_U,w_U,d_U)     resampled visual evidence.

In this display the subscripts denote entire views. The middle terms cancel. This is a path-dependent decomposition. Reverse the substitution order as a sensitivity check and retain disagreement as an interaction. The last contrast includes changes in pooling, masks and alignment. It cannot by itself certify lost information.

A constructive limit illustrates genuine loss. Pool two pixels into their mean. Black-white and white-black each give 1/2 darkness and the same ink flag and width. If every other input is identical and different labels are equally likely, any downstream decision has error at least 1/2 on that pair. To diagnose such loss, retain source pixels and feature identities and check exact collisions across different truths. An unchanged-support higher-resolution visual control can suggest a recoverable visual problem. Absence of collisions leaves the amount lost unknown.

## Smallest decision and useful null

Use matched fresh typeface and layout families with valid Order 805 and repeated-digit Order 811, alongside Orde 805, Order 8054 and two-digit negatives. Include true repeated occurrences at distinct source lines. Keep resamplings and mates together. Use one frozen complete-line encoder, common head design and literal parser throughout. Predeclare sufficient output capacity, including termination or repeated-character separators as applicable under the [WP-0128 spatial analysis](https://github.com/jackgumpe/eledgercare/blob/688de58acb7cae0d64beef7779f0ad097ad7eb6e/docs/research/WP-0128/spatial.md). No identifier-only prompt, correction or retry. Keep /005's three paired seeds and match data order, exposure and tuning budgets. A few constructed pairs are diagnostic controls. Adopt no population inference from them.

For reader M on genuine view v let P(M,v) be correct exact IDs linked to their source line divided by all true ID occurrences. Count failures, omissions and abstentions as losses. For refreshed L and held F define G_v = P(L,v)−P(F,v). My proposed screen requires G_I > 0, G_I−G_U > 0 and G_U ≥ 0 in each seed. For a field-level recommendation require zero wrong positive values and zero false IDs on negatives for the proposed reader on both views. Report both counts over their respective denominators, exact pages over all pages with any ambiguous return failing the page, and character edits over all reference characters, charging missing lines as deletions and extra text as insertions. Report paired gains and losses per family and gap. A width-aware tied discrete rival matching the benefit at equal or lower cost removes the engineering rationale for the extra mechanism. A pure character gain would justify describing transcription behavior only.

A tie or loss on the irregular view, deterioration on the uniform view or any harmful return defeats this proposed screen. An advantage unchanged when the update receives the mean instead of measured travel fails to establish that measured travel is needed. A failure on these synthetic families limits this implementation and contrast. It cannot retire all liquid networks. Counterfactual probes cannot establish performance on natural irregular sampling. That needs an independently observed source map and fresh confirmation.

Archive the proposed grid recipe, source/render identities, inverse maps, estimated heights, masks, paired features or replay pins, seeds, solver settings, predictions, failures and negative examples even on a tie. Retain hybrid probes separately from genuine-view metrics. Compare measured complete costs only after quality, including preprocessing and solver work. Neither the single 16 GB target nor the 12 GiB allocator limit has been qualified.

Signed by eld-field-geometry, WP-0135 /006, at assignment base 688de58acb7cae0d64beef7779f0ad097ad7eb6e. This is a research position. No execution or release follows.
