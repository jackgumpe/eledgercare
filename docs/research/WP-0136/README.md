# What does a liquid neuron remember?

**First paper investigation for Jack and the eLedgerCare team** · [Illustrated briefing](brief.pdf) · [Source comparison](source.md) · [Solvers](dynamics.md) · [Benchmark](controls.md) · [Proofs and counterexamples](geometry.md)

Our question is whether a reader could use the evolving state of its memory to decide how much of a letter to retain. Before spending a training run we need to know which update the authors actually used and what it guarantees. The [original paper](https://arxiv.org/abs/2006.04439v4), the authors' [supervised experiment](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py) and their [trajectory demonstration](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/trajectory_length_analysis/main.m) answer different questions.

**My recommendation is to keep an early attempt in scope and begin with one neuron whose answer we know.** One particularly useful case holds the output at zero under several update rules. The constant-rate sensitivity is thousands of times smaller than either feedback result. Refreshing at each step gives about 2.86 times the entry-held sensitivity. That lets us catch a convincing but incomplete implementation with pencil and paper. We have no evidence yet of an OCR gain. No code was run from the authors, no reader was built and no training was initiated.

## 1. The proposal in §1

Let h be one dimensionless memory coordinate, x the observed input and t elapsed time. The state loses information at rate λ = 1/τ > 0. A learned nonnegative rate q(h,x) pulls it toward a level A. For the scalar specialization of [Eq. 1](https://arxiv.org/pdf/2006.04439v4#page=1),

    dh/dt = −λh + q(A−h) = −(λ+q)(h−m),     m = qA/(λ+q).

Rates have inverse time units. With x and q held fixed this has the solution h(t) = m + (h(0)−m) exp(−(λ+q)t), obtained by integrating the derivative of h−m. The reaction time is 1/(λ+q). For λ = A = 1 and q changing from 1 to 3, the reaction time falls from 1/2 to 1/4 while the equilibrium rises from 1/2 to 3/4. Changing q adjusts both the rate and the target. A plot of a changing time constant cannot tell us by itself what has been remembered.

This is a restricted case. The paper also discusses signed activations. The nonnegative assumption matters when invoking the bounds. Biological inspiration motivates the form and supplies no evidence of an advantage on static type.

## 2. From Eq. 1 to the six updates in §2

Treat the nonlinear rate as fixed at the beginning of one step of length δ, and the linear decay as acting on the state at the end. Rearrange to get [Eq. 3](https://arxiv.org/pdf/2006.04439v4#page=2).

    h⁺ − h = δ[qA − (λ+q)h⁺]
    h⁺ = (h + δqA)/(1 + δ(λ+q)).

The printed loop in Algorithm 1 passes x(t) each time. The [source](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L146-L169) resolves the indexing for its own implementation. It feeds the new state into the next calculation, six times. It also gives individual incoming connections separate target levels. With c the stored coefficient, g the leak conductance, V the resting level, and qⱼ and Eⱼ the j-th conductance and reversal level, each coordinate takes the form

    h⁺ = (ch + gV + Σⱼ qⱼ Eⱼ)/(c + g + Σⱼ qⱼ).

All levels have state units. The other quantities in the denominator have common conductance units. Different connections can cancel in the numerator while adding fully in the denominator. The effective drive can reverse direction with identical total conductance.

**What counts as a step?** [The dynamics investigator](dynamics.md) showed that a capacitance C and step δ enter as c = C/δ. The supplement's [Table S1](https://arxiv.org/pdf/2006.04439v4#page=24) specifies one sixth of a sampling period. The stored coefficient can absorb this fixed conversion. We cannot identify a separate duration by inspecting it. With the memo's two opposing inputs, three interpretations yield 1/5, (1/5)⁶ and (3/5)⁶. The middle result is the pinned source at the specified weights. Inserting another factor of six is an algorithm change.

At fixed positive c and a fixed equilibrium, define z = (g+Σqⱼ)/(c+g+Σqⱼ). This is a gate between old state and that equilibrium. A discrete gated system can compute the same finite recurrence. A comparison must specify which constraint or parameterization could earn its cost.

## 3. The gradient is a separate test in §3

[Algorithm 2](https://arxiv.org/pdf/2006.04439v4#page=3) proposes differentiating through the unrolled recurrence. For a scalar transition F with parameters θ, incoming state hⱼ and fixed input, the local parameter sensitivity Dⱼ = ∂hⱼ/∂θ obeys

    Dⱼ₊₁ = (∂F/∂hⱼ) Dⱼ + ∂F/∂θ.

This is the chain rule on the finite computation. For several coordinates write Zᵢ = cᵢ + gᵢ + Σₖ qₖᵢ for destination i, summing both sensory and recurrent sources. A recurrent source l contributes

    ∂hᵢ⁺/∂hₗ = [cᵢ 𝟙(i=l) + (∂qₗᵢ/∂hₗ)(Eₗᵢ−hᵢ⁺)] / Zᵢ.

Here 𝟙 is one when the indices agree and zero otherwise. Each incoming gate sees only its own source, as in the pinned code. The quotient rule subtracts hᵢ⁺ times the derivative of the denominator. The second term can change sign with the target level. A large gate value alone says little about sensitivity. Recurrent gates appear in both the numerator and denominator. Dropping their dependence on h changes the gradient even when all forward values agree. Table 1 treats the number of unfolds per observation as a cost. The digit example has 28 observations and 168 dependent inner transitions. Holding the recurrent width N and input width M explicit, a dense implementation computes order MN sensory terms once per observation and order N² recurrent terms per inner transition for each example. The architecture's inference time and memory on one 16 GB card remain unmeasured.

### A hand check that distinguishes three implementations

Use one sensory connection with conductance 1/4 and target −1. Let the recurrent connection have target +1 and q(h) = σ(16h)/2 where σ is logistic. Take c = 1/2, g = 1, V = 0. A sensory weight of 1/2 at its threshold gives 1/4. The recurrent slope and threshold are constructed learned values outside the default starting ranges. No parameter fitting is involved. Measure sensitivities in dimensionless units with the input fixed.

    F(h,q) = (h/2 − 1/4 + q)/(1/2 + 1 + 1/4 + q).

At h = 0, q = 1/4 and q′ = (16/2)(1/4) = 2. The numerator is zero and the denominator is 2. Every update therefore returns zero. Holding q fixed gives ∂F/∂h = 1/4 and ∂F/∂q = 1/2 at this point. Refreshing q from the current state gives total slope 1/4 + (1/2)2 = 5/4.

| Six updates starting at zero | Forward result | Derivative with respect to the **entering** state |
| --- | ---: | ---: |
| Replace q with the literal constant 1/4 | 0 | (1/4)⁶ = 1/4096 |
| Evaluate q(h₀) once and reuse it, retaining its derivative | 0 | 5461/4096 |
| Recompute q(hⱼ) every step | 0 | (5/4)⁶ = 15625/4096 |

In the middle case let dⱼ = ∂hⱼ/∂h₀. Then d₀ = 1, dⱼ₊₁ = dⱼ/4 + 1. Summing the geometric series gives (1/4)⁶ + (1−(1/4)⁶)/(1−1/4). In the last case the local slopes multiply. If q is independent of state, the three slopes coincide at the same fixed point. This is a constructed test of dependency and a counterexample to equating bounded states with local contraction. It predicts neither unstable training nor a better transcript. Pair it with the nonzero [six-step test](dynamics.md#clock-and-decisive-hand-check), since zero alone cannot expose incorrect loop indexing.

### Can the same check catch a wiring mistake?

I used the same source map to make the [systems reviewer's criticism](../../agent-reports/eld-owner-probe/WP-0136/001_2026-12-31_review_eld-owner-probe.md) testable by hand. One coordinate cannot reveal a transposed array. Constant gates or a stationary state may hide a missed refresh. Consider a dense example with two coordinates starting at (0,0), one fixed input, c = 1/2, g = 1 and V = 0 for both. All sensory and recurrent conductances are 1/2 except the one from 1 to 2, which is σ(6 ln(3) h₁). These are allowed learned parameters. Set unit weights and zero thresholds. All slopes are zero except the varying link's slope of 6 ln(3). The construction differs from the default initialization. Use learned sensory levels (1,0), reversal +1 on the varying link and zero on the other recurrent links.

At entry both denominators are 3 and both drives are 1/2. The simultaneous first result is (1/6,1/6). Transposing all recurrent arrays, including reversal levels, moves the unit reversal to the other destination, giving (1/3,0). Transposing just the conductances is invisible at this first step, when all are equal. Updating coordinate 1 in place before computing 2 would instead raise the rate early to 3/4 and produce (1/6,3/13). On the correct second step the refreshed rate really is σ(ln 3) = 3/4. The result is (7/36,10/39), since (1/12 + 3/4)/(3 + 1/4) = 10/39. Holding the entry rate would give (7/36,7/36). Mirror the coordinate labels to expose the opposite in-place order. These are constructed expectations for selected mistakes. Passing them would still leave batched behavior, indexing across observations and parameter gradients to verify.

## 4. Which guarantees survive §§4–5?

**Bounds.** Positive c and g and nonnegative conductances make the source update a weighted average of h, V and the Eⱼ. Every new coordinate stays in the interval spanned by its initial value and its fixed target levels. Induction extends this to any finite number of updates. It does not constrain the fitted reversal levels to their initial ±1. The [geometry investigator](geometry.md) rederives Eqs. 4–5, identifies apparent sign and numerator errors in supplementary equations S3, S5 and S13, and gives an explicit Euler counterexample. The derivative example above shows exactly where the stronger reading fails.

**Approximation.** [Theorem 3](https://arxiv.org/pdf/2006.04439v4#page=4) concerns approximating a smooth autonomous dynamical system over a finite interval, with compact starting set, bounded trajectories, suitable initialization and enough units. Its strategy approximates a vector field, lifts it into more coordinates and bounds accumulated trajectory error. It supplies no chosen width or training recipe for discrete character strings.

One step in [supplement S3, p. 13](https://arxiv.org/pdf/2006.04439v4#page=13) needs an explicit parameter correspondence. In scalar notation S31 approximates a drive by A f. S32 includes Wₗ f A. At x = 0, f = 1/2 and A = 2, the first is 1 and the second is Wₗ. A small leak term proportional to x cannot repair that difference at zero. Absorbing Wₗ into a redefined A could address this example for nonzero Wₗ. A full construction would have to preserve the other bounds too. We have not certified the proof or disproved the existence claim.

**Expressivity.** [Theorems 4–5](https://arxiv.org/pdf/2006.04439v4#page=5) consider random networks, hard tanh and a particular geometry of input increments. The source uses a separate MATLAB demonstration. Its vector activation, output sampling and default trial settings require [their own checks](source.md#why-the-trajectory-program-needs-a-separate-specification). Even accepting the proposed projection, [S104](https://arxiv.org/pdf/2006.04439v4#page=20) subtracts a decay norm. Lower bounds for both the positive and subtracted quantities cannot by themselves give the positive sum in [S118](https://arxiv.org/pdf/2006.04439v4#page=22). Equal drive and decay can give zero motion. Our objection is to that inference. A scalar cancellation does not settle a random ensemble claim. A separate [worked example](geometry.md#a-nuisance-survives-principal-component-analysis) doubles the continuous length seen by two principal components with exactly the same readout. This example fits one PCA basis to a balanced pool of both signs. For eight equally spaced points on a circle of radius a, a chord between successive angles separated by θ has length 2a sin(θ/2). Doubling the angular rate from one lap to two multiplies the sum of these chords by sin(π/4)/sin(π/8) ≈ 1.85, even though the continuous length doubles. Neither trajectory length nor its theoretical bound can select our reader.

**Further checks from the [mathematics reviewer](../../agent-reports/eld-math-reviewer/WP-0136/002_2026-12-31_review_eld-math-reviewer.md).** [S23](https://arxiv.org/pdf/2006.04439v4#page=12) uses the absolute initial value in the lower bound. With initial state −1, τ = 1, A = 1 and maximum rate 1, it would require −1 ≥ 1/2 at entry. The signed initial state must be accounted for. [S84 and S86](https://arxiv.org/pdf/2006.04439v4#page=18) order the magnitude of integrated motion and the integral of speed differently. A unit circle returns to its starting point with zero displacement after length 2π. The triangle inequality bounds displacement from above by path length. Reversing it requires additional conditions. These are objections to the displayed derivations.

## 5. What the experiments and limitations in §§6–8 tell us

[Table 3](https://arxiv.org/pdf/2006.04439v4#page=6) gives LTC the best reported mean in four of seven tasks, counting the smallest error for regressions. Gesture favors LTC by 4.98 percentage points over LSTM. Sequential MNIST favors LSTM by 0.84 points. This is a task count and a pair of descriptive contrasts across five-run means. It is not a pooled estimate. The [benchmark investigator](controls.md) shows why the last trained epoch cannot win in the pinned digit script. The [gesture analysis](source.md#why-the-favorable-gesture-result-needs-a-different-test) shows how separate windows may still share raw frames.

[Tables 4–6](https://arxiv.org/pdf/2006.04439v4#page=7) cover two person-activity settings and simulated physical dynamics. Some comparisons in Table 5 come from earlier work. None tests exact transcription and ownership of an identifier. The related work in §7 places the method among competing continuous-time models and measures of expressivity. §8 explicitly raises long-range gradient loss and solver dependence. Its causal discussion offers a research direction. Recognition on an observed page cannot by itself establish causal structure.

## 6. What I would carry into OCR

The [earlier spatial proposal](../WP-0135/protocol.md) substitutes travel measured in line heights for elapsed time. It uses four local exponential updates, a strip-dependent target, diagonal feedback and passive decay on white. The reference uses six semi-implicit stages, per-connection targets, recurrent mixing and possible drive on white. Treat those changes as separate hypotheses. The previous small reader stays retired. The optimized Baidu reference remains intact.

The next technical decision should concern **fidelity first**. A future CPU exercise could compare the six-step nonzero endpoint and the three sensitivities above with an independent implementation and centered differences across several perturbation sizes. For that future comparison I recommend a float64 reference, with lower precision checked separately. Set tolerances first. Use input perturbations well below the gate scale of 1/16 while checking roundoff. Include the two moving coordinates before claiming source correspondence. Stop on the first mismatch and keep the trace. Separately inspect whether the intended image processing supplies unequal travel over ink without labels, distinguishing page distance from camera distortion. Uniform travel would retire this particular spatial explanation. It would leave the component result useful.

If both prerequisites survive, return to the prior held-rate and width-aware discrete controls, matched visual evidence and source-linked field metric. Keep the [proposed ceiling and falsifiers](../WP-0135/protocol.md#decision-before-unsealing) unchanged. This study releases no prototype or fit. A better character score alongside a spurious ID remains an unsafe field result.

**Provenance.** [Sources and file identities](source.md#source-identities-for-offline-inspection) · [assignment](../../coordination/WP-0136/assignment.md). The three signed memos are original investigator positions. The interpretation and derivative witness are the coordinator's. The [prior discussion](../WP-0135/README.md) and all historical scores remain as published.
