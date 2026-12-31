# What do the six updates measure?

**Does the TensorFlow cell implement a single reversal level and six equal fractions of one observed interval?** The pinned source chains six updates with the paper's implicit treatment of decay. Different synapses can pull toward different levels. The duration convention requires a parameter interpretation. These distinctions change how one would test the earlier spatial proposal.

## From one equation to one update

For one state coordinate x, the [paper, v4, pp. 1–2, equations 1–3](https://arxiv.org/pdf/2006.04439v4) uses an inverse time constant λ = 1/τ, a network output f in inverse time units and a fixed level A in state units. Evaluate f on the entering state, input and time. Equation 2 treats linear loss implicitly over duration δ. Thus

$$
\dot x=-\lambda x+f(A-x),\qquad
x^+-x=\delta[fA-(\lambda+f)x^+],\qquad
x^+=\frac{x+\delta fA}{1+\delta(\lambda+f)}.
$$

This division requires a nonzero denominator. Section 2 allows general activations. Positivity needs additional assumptions as in supplements S1–S2. Algorithm 1 repeatedly passes the same x(t) on its printed right-hand side. Read literally with fixed input and time, this overwrites the same answer. The reference cell resolves the ambiguity for this revision by feeding each result forward.

## What the implementation fixes

References below use [ltc_model.py at 4a8a4fa](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L146-L169). For each batch member take M inputs and N states. Lines 25–49, 59–74 and 95–108 select six semi-implicit updates, apply a learned featurewise affine input map and return the last state. Lines 111–144 and 230–234 define separate M × N sensory and N × N recurrent arrays. For destination i and source j, let sⱼ be a mapped input or current state and

$$
q_{ji}=W_{ji}\,\operatorname{sigmoid}(k_{ji}(s_j-\mu_{ji})).
$$

Here μ is a threshold in source units and k a slope in inverse source units. For one destination suppress i. Let v be its state, Eⱼ the individual reversal levels, V the leak level, g the leak conductance and c the source variable `cm_t`. All levels share state units. Conductances qⱼ, g and the coefficient c have common units in this sum. Lines 146–169 cache sensory contributions, refresh recurrent ones from the preceding vector and sum over both source groups. With $Q=\sum_j q_j$ the simultaneous update is

$$
v^+=\frac{cv+gV+\sum_j q_j E_j}{c+g+Q}.
$$

With finite values and positive c,g and nonnegative weights this is a convex average. As /006 argues, the hull of the initial state, V and all Eⱼ therefore bounds each subsequent state by induction at fixed parameters. Cancellation can give tighter bounds. The ±1 reversal initialization does not bound later learned levels. Lines 236–243 clip c,g and both weight arrays. [smnist.py, lines 70–81 and 154–157](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/smnist.py#L70-L81) selects this path for `ltc` and applies the constraints after training updates.

## When can a single A replace the reversals?

Center the state at the leak level, $x=v-V$. Set $R=\sum_j q_j(E_j-V)$. Then $x^+=(cx+R)/(c+g+Q)$. With the same leak and summed conductance, equation 3 requires $\delta\lambda=g/c$, $\delta f=Q/c$ and **R = QA at every admissible configuration**. These conditions also suffice by substitution. When Q = 0, nonnegative conductances force R = 0. For Q positive the weighted mean R/Q must stay constant.

Equal reversals or fixed relative conductances suffice. More generally every allowed conductance vector must be orthogonal to the vector with entries $E_j-V-A$. If they span the source space each entry must vanish. With V = 0 and reversals +1 and −1, swapping conductances (3/4, 1/4) to (1/4, 3/4) keeps Q = 1 while R changes from 1/2 to −1/2. Even changing the constant leak cannot reconcile those two drives at the same total decay. This comparison preserves the separate rate and drive coefficients. Matching one trajectory alone is weaker.

## Clock and decisive hand check

[Supplement S5](https://arxiv.org/pdf/2006.04439v4#page=22) specifies six steps but describes the fraction using frequency. Frequency has inverse duration units. The [README, line 74](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/README.md#L74) gives the dimensionally coherent interpretation δ = P/6 for observation period P.

For capacitance C in conductance × time units, applying the same implicit split to $C\dot v=g(V-v)+\sum_j q_j(E_j-v)$ gives **c = C/δ**. The source initializes c at 1/2 and g at 1 and learns both. No duration enters the fused branch explicitly. A learned c can absorb a fixed sixth by setting c = 6C/P within its permitted range. This parameter conversion need not preserve initialization, clipping or optimization. Scaling c,g and all incoming weights by one positive factor leaves that destination's update unchanged. The map uses ratios to c. Even knowing the stored coefficients leaves C and δ confounded.

Lines 171–228 use c as the derivative divisor and 0.1 as the step for the optional Runge–Kutta and explicit Euler branches. If c means the same capacitance in all three branches, their six steps span 0.6 versus 6 implicit time units. That conditional comparison establishes no physical duration.

**Hand check.** Set c = 1/2, g = 1, V = 0 and start a probe at v = 1. Take one sensory and one recurrent synapse with opposing unit reversals. Unit weights and zero slopes give constant conductances 1/2 each. These parameters are admissible after initialization. Each update divides v by five. Literal overwriting leaves 1/5, chaining yields $(1/5)^6$. Taking C = 1/2 and δ = 1/6 instead requires c = 3 and gives $(3/5)^6$. I agree with /005 that the script cannot identify the historical five runs. A contemporaneous record relating stored c, intended C and observation period would settle the clock convention.

## Consequence for OCR

At fixed C, P and conductances, refining six steps to K requires $c_K=KC/P=(K/6)c_6$. Holding c fixed changes the nominal total duration. For unequal positive strip widths Δ in line heights one would need $KC/\Delta$ with spatial units, or explicit steps Δ/K. Bypass zero travel. A constant learned c cannot absorb arbitrary widths.

The [prior OCR protocol](../WP-0135/protocol.md) uses four exponential substeps, scalar feedback, a bounded strip target and passive white-space decay. The source allows cross-channel feedback and active synapses even at zero input. Keep these as distinct designs. First require any future fidelity reference to distinguish the three hand endpoints above. Passing would establish update semantics only.

*Signed by eld-rd-carbon · WP-0136 /004 · source reading and hand derivation only.*
