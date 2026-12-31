# Does a longer liquid trajectory imply better reading?

A reader can trace twice the distance in its first two principal components while every output score stays unchanged. I would retain a conditional state bound as an engineering check and compare a refreshed spatial rate with the same rate held at strip entry. Path length alone cannot decide between them.

## What transfers from §4?

In [Hasani et al., v4, Eqs. 1, 4–5 and supplements S1–S2](https://arxiv.org/pdf/2006.04439v4), take one state h with leak λ = 1/τ > 0, zero resting level, reversal levels Aⱼ and rates qⱼ satisfying 0 ≤ qⱼ ≤ Wⱼ for incoming connections j. State and levels have the same units. Rates are inverse time. In a proposed spatial version substitute travel in local line heights for time and express rates per line height. For total W = Σ Wⱼ,

    h′ = −λh + Σ qⱼ(Aⱼ−h)
    τ/(1+τW) ≤ 1/(λ+Σ qⱼ) ≤ τ.

The reciprocal inequality follows by bounding the sum. It describes the instantaneous coefficient. With state-dependent rates the derivative of the vector field also contains Σ qⱼ′(h)(Aⱼ−h), so this coefficient alone cannot guarantee that nearby solutions converge.

For finite levels, continuous locally Lipschitz dynamics and initial h inside the interval spanning zero and all Aⱼ, the field points inward or tangent at both ends. Above its maximum M each term pushes downward and below its minimum each pushes upward, preventing escape. Apply this argument separately on successive held-input strips. An arbitrary initial h requires enlarging the interval to include it. For example h(0) = 2 already violates the claimed [0,1] interval with A = 1.

**Apparent transcription issues.** S3 changes the drive sign from S2. S5 drops τ from the numerator in Eq. 4. With τ = 2 and W = 1 the minimum coefficient time is 2/3, whereas S5 gives 1/3. At the lower endpoint S13 needs ≥ in place of ≤ to support S14. The inward-field argument avoids inferring exact finite steps from an approximate derivative. A large explicit Euler step can still overshoot. With λ = 1, q = 0, h = 1 and step 3 it gives −2.

**Source check.** As /004 emphasizes, the [pinned TensorFlow cell, lines 25–45, 111–169 and 230–243](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py) defaults to six repeated semi-implicit updates. Each coordinate uses

    h⁺ = (c h + g E + Σ aⱼ Aⱼ)/(c + g + Σ aⱼ).

Here c is the stored cm_t coefficient, g the leak conductance, E the learned leak level and aⱼ the sensory and recurrent conductances after sigmoid gating. In the ratio all weights share a common scale. Given c,g > 0 and aⱼ ≥ 0 this is a convex combination. Induction preserves the hull of the initial state, E and all reversal levels across six steps and subsequent observations. The clipping routine covers conductance weights, leak conductance and c. Learned levels can depart from their initial ranges. This guarantee is conditional on fixed finite levels and valid coefficients. I agree with /005 that source inspection cannot establish historical fit identity.

## Where the expressivity argument needs more evidence

**Theorem 3 and S3.** The target is a bounded finite-horizon rollout of an autonomous continuously differentiable field with compact initial set and suitable network initialization. The closing remarks assume no external input. Even granting the existence result, it supplies neither a trained finite-width recognizer nor a margin for discrete symbols. The displayed intermediate bound S23 also needs correction. At τ = A = 1, rate bound M = 1 and h(0) = −1 its absolute-value lower endpoint is 1/2 at time zero. The signed initial value matters.

**Theorems 4–5.** Section 5.1 examines random networks driven by a circle and projects hidden states onto two principal components. Eq. 9 inherits Hard-tanh and a two-dimensional input with a perpendicular component between successive points. Repeated identical nonzero white-strip features have none. The expectations over random parameters differ from a trained reader. Hidden width k counts units, independently of raster columns and solver steps. For fixed positive weight and bias scales σw and σb, put S = σw² + σb². The explicit base σw√k / √(S+k√S) tends to σw/S^(1/4). At fixed depth and step count that factor alone cannot establish §5.2's linear growth with width. Any remaining width dependence needs a separate argument.

**Chair's objection sustained.** A scalar equilibrium cannot decide the ensemble theorem. It locates a missing inequality. Even granting the projected dynamics in S99, denote the projected drive by B and decay by C. The reverse triangle inequality used in S104 yields

    E‖B−C‖ ≥ E‖B‖ − E‖C‖.

S114 lower-bounds the subtracted term. S117 lower-bounds the drive. These directions cannot justify adding positive contributions in S118. A lower bound by subtraction needs an upper bound on decay, or direct control of cancellation. With λ = 1, Hard-tanh output 1/2, A = 3 and h = 1, drive and decay both equal 3/2 and speed is zero. Even random equal vectors B = C can have strictly positive expected norms and zero difference. Neither example claims the paper's joint distribution. S106 also needs justification of expectation factorization because the state depends on the rates. Further, a fixed projection P gives the projected derivative P h′. Replacing h with its projection inside the nonlinear field in S98–S99 needs closure. If a retained coordinate receives Hard-tanh of a discarded coordinate, two states agreeing in projection but differing there by ±1/2 can have different projected derivatives. Eq. 9 remains unverified here.

## A nuisance survives principal component analysis

Take balanced lines with an observable mark of sign r = ±1. For normalized travel t from 0 to 2π, consider a three-dimensional state with nuisance frequency n = 1 or 2,

    h(t) = (a(cos(nt)−1), a sin(nt), c r t/(2π)),    a = 1/8, c = 1/16.

Both start at zero. Under uniform travel pooled over both signs, centering removes the first-coordinate offset. Orthogonality and sign balance give covariance diag(a²/2,a²/2,c²/3). The first two principal components span the nuisance plane even if the basis rotates. Eight equally spaced samples t = 2πj/8, j = 1,…,8, give the same first two variances for both frequencies, and third variance at most c² < a²/2. Their continuous projected speed is a × n, hence length 2πan doubles. The linear score h₃ is unchanged at every point and has final signed margin c. This bounded example is realizable under the proposed variable-target dynamics h′ = −2h+A(t) by taking A = h′+2h. Each component has absolute value below one, since the largest bound is (n+4)a ≤ 3/4. This challenges transfer of the metric to reading, independently of Eq. 9.

## Smallest future decision

First confirm variable observed travel over ink without using truth. Compare held and refreshed rates with identical geometry, visual features, four equal substeps, decoder and paired seeds under the [prior two probes](../WP-0135/geometry.md). Require better exact linked IDs over all irregular-view targets without uniform losses, wrong values or false completions on negatives such as Order 8054. Count missed and abstained targets as failures. A path-length gain alone fails. Preserve paired errors and maps. No experiment is released.

Signed by eld-field-geometry, WP-0136 /006, base 844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8.
