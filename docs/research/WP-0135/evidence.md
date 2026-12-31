# What the liquid-network papers allow us to infer

**The question for the paper is what was demonstrated. The question for eLedgerCare is which assumptions must survive translation to printed lines.** One can believe the first result and still doubt the second. Use this reading guide with the [research charter](README.md). This targeted review covers the two papers named in [our prior work](../WP-0128/state.md). Systematic coverage and replication remain open. Jack referred to a paper without a new attachment. The primary identification below is the chair's working assumption.

## 1. Identify the claim and its strongest rival

[Hasani, Lechner, Amini, Rus and Grosu, *Liquid Time-constant Networks*, arXiv v4, 14 December 2020](https://arxiv.org/abs/2006.04439v4). Read the [paper](https://arxiv.org/pdf/2006.04439v4) twice. First mark each mechanism, assumption, result and population. Then attempt to break the inference at the transition between them.

| Where to look | What to reconstruct | What could still be wrong in our application |
| --- | --- | --- |
| §1, Eq. 1 | A recurrent state changes both the effective rate of relaxation and the drive toward a target. | A width-aware discrete gate could implement the same step. A rate varying with the input alone is a weaker claim than recurrent feedback. |
| §2, Eqs. 2–3 and Algorithm 1 | A numerical step treats the linear decay implicitly while evaluating the nonlinear part from available state. | Changing the step count changes the numerical map even when feedback is absent. Inspect interval length as well as loop count. |
| §3 and Algorithm 2 | Training differentiates through the unrolled updates. | Bounded forward states do not guarantee well-conditioned gradients, fast kernels or affordable activation memory. |
| §4, Eqs. 4–5, supplement S1 | Read the nonlinearity, conductance, coefficient and initial-state assumptions alongside the bounds. | The illustrative activation choices in §2 do not justify importing positivity into every possible implementation. A bound on trajectories is different from convergence of two trajectories. |
| §5 | The expressivity argument involves dynamical trajectories under particular assumptions. | More trajectory length does not imply more readable digits, fewer omissions or better generalization to typefaces. |
| Table 3 and the sequential MNIST dataset description, PDF pp. 6 and 23 | Each example has 28 successive 28-dimensional observations and one digit label. Across five runs, LTC reports 97.57% mean accuracy, LSTM 98.41%. On gesture recognition LTC reports 69.55%, LSTM 64.57%. | The direction of the comparison changes by task. Recognizing one digit supplies no test of transcription, spaces, link ownership or false completion. |

Use the [authors' LTC repository](https://github.com/raminmh/liquid_time_constant_networks) as a future implementation cross-check. The paper is the current object of study. Before reproducing results, pin a specific author revision and reconcile notation, state initialization, parameter constraints, number of updates per observation, effective elapsed interval, optimizer and split. This discussion neither retrieved an executable checkout nor certified parity. Never count matching a few hand calculations as reproducing Table 3.

## 2. Distinguish the related paper

[Hasani et al., *Closed-form continuous-time neural networks*, Nature Machine Intelligence 4, 992–1003 (2022)](https://www.nature.com/articles/s42256-022-00556-7). See [open article, Eqs. 1–4, Table 4, event construction in Methods](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf). The derivation studies a restricted scalar problem. The practical gated cell is an approximation with learned functions. It does not integrate the general feedback system exactly.

For previous state h, input x, interval d and compatible learned functions f, g, k, write the Eq. 4 gate as p = σ(−f(h,x)d), where σ is the logistic function. The update is p ⊙ g(h,x) + (1−p) ⊙ k(h,x) with componentwise multiplication. At d = 0 the output averages the heads. If h = 1 and both heads are zero, the output is zero. The identity at zero travel would have to be enforced separately if required. Padding must skip a transition. An observed interval and a masked position have different meanings.

The second paper forms irregular events by combining runs of equal values in a flattened input. This changes what counts as an observation. On that task the five-run Table 4 means are 95.42% for standard CfC, 96.99% for the no-gate variant and 98.09% for the mixed-memory variant. Reporting the highest as plain CfC would change the mechanism under comparison. Subtracting these numbers from the first paper's sequential MNIST scores would mix distinct inputs and tasks. The [CfC source repository](https://github.com/raminmh/CfC) is a separate future pin. There is no reason to assume a particular library's default cell equals either paper.

## 3. A mathematical reading exercise

Take one coordinate h, interval d ≥ 0, positive leak λ, conductance q in [0,Q] and target A in [−1,1]. The spatial proposal constrains the coefficients, and can make A input-dependent. These are local modeling decisions. In the source dynamics the independent variable is time. For OCR the proposed independent variable is distance in units of local line height. Rates use inverse units. Hold input and coefficients constant on the interval. Let a = λ+q and m = qA/a. Then

    h′ = −λh + q(A−h) = −a(h−m)
    F(h,d) = (h + d q A)/(1 + d a)
    E(h,d) = m + (h−m) exp(−a d).

F is obtained by solving F−h = d(−aF+qA). E follows from integrating the derivative of h−m. The effective relaxation length is 1/a, between 1/(λ+Q) and 1/λ. Both maps mix h and m with nonnegative weights summing to one. Consequently they keep h in [−1,1] when initialized there, also after repeated recomputation satisfying these bounds. With signed q the argument may fail. At λ = 1, q = −2 and d = 1 the fused denominator is zero. With feedback q(h), E is exact only within the step with coefficients held. It is generally approximate for the underlying nonlinear evolution.

**The discrete rival can be identical.** Write an update as h + z(m−h). For F, z = ad/(1+ad) = σ(log(ad)) when ad > 0. For E, z = 1−exp(−ad). At d = 0 explicitly set z = 0. A discrete gate with the same coefficients can match either single step exactly. If q is state-dependent and recalculated at each step, a discrete implementation can also copy that recurrence. A win over a named competing gate would compare inductive biases and training. It could not demonstrate that continuous time is mathematically indispensable.

**The solver can change a decision with no feedback.** For h = λ = d = 1 and q = 0, F gives 1/2. Four applications at d/4 give (4/5)⁴ = 0.4096. E gives exp(−1) ≈ 0.3679 for any subdivision. At threshold 0.45 the two numerical resolutions disagree despite having no drive. Hold total travel fixed when refining steps. With held coefficients E(E(h,s),t) = E(h,s+t) by multiplying exponentials. Refreshing the coefficients invalidates that particular proof. Use [the earlier counterexample to contraction](../WP-0128/state.md) and the [dynamics memo](dynamics.md) to check that state, derivative, discretization and output claims remain distinct.

## 4. Evidence transfer and research discipline

- [Tallec and Ollivier, *Can recurrent neural networks warp time?*](https://arxiv.org/abs/1804.11188) motivates giving measured intervals to a gated rival. [STREAM](https://arxiv.org/abs/2411.12603) is a precedent for sequence models on sparse geometric observations. Neither supplies paired eLedgerCare transcription results or a novelty claim.
- [Pineau et al., reproducibility program](https://www.jmlr.org/papers/v22/20-303.html) motivates a checkable record and independent reconstruction. [Bouthillier et al., *Accounting for Variance in Machine Learning Benchmarks*](https://arxiv.org/abs/2103.03098) motivates separating training initialization, data sampling and search variation. Our prospective caps are decisions about research spending. They do not confer statistical power.
- Our [previous held-out evidence](../WP-0134/findings.md) includes 389 lost fresh-family successes when replacing true strips with predicted tight strips. On Noto Serif all 384 reference transcripts contained the target number but lost the final letter of Order. The mixed reader using automatic tight word crops made 13 extra returns on 1,920 negatives across five faces. All came from four-digit negatives. Other reading paths had separate counts. These observations motivate separate visual, geometry and false-completion probes. They cannot tell us whether a liquid cell helps.

**Output of a future replication review.** For every claim, record the exact source location, equations and units, author-code revision if used, assumptions, protected evaluation population, minimal reproducer, comparator, error tolerance, observed disagreement and whether it affects the decision. Record an unavailable detail as unknown. A failed faithful reproduction, an implementation error, and failure after translating a method to OCR answer three different questions. Preserve each separately.
