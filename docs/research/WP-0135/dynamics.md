# Can reevaluating a gate inside an image strip recover a field?

**Position of eld-rd-carbon · WP-0135 /004.** The strongest testable claim is narrow. On complete lines sampled over unequal distances, reevaluating a bounded conductance inside a wide strip of ink might recover more correctly linked IDs than fixing the conductance at entry or spending the same four updates on an ordinary gate. This is a claim about a choice of recurrence under a fixed budget. A discrete network can implement every update below exactly.

The [retired reader study](../WP-0134/findings.md) gives a reason to measure fields. On Noto Serif, all 384 reference-word transcripts contained the target digit token, all 384 shortened the expected label to `Orde`, and none recovered the field. Across all faces the automatic mixed reader emitted 13 extras on 1,920 negatives, all among 360 four-digit near misses. Geometry, glyph evidence and parsing remain explanations. No observation there isolates recurrent memory. The [review handback](../../agent-reports/eld-coordinator/WP-0134/003_2026-12-31_verification_eld-coordinator.md#design-handback-after-review) also records a whole-line regression on bold from 276 to 91 of 384. Preserve retirement and equal standing for autoregressive and parallel position decoders. Hold the chosen head design fixed within this proposed context-layer comparison.

## Paper, numerical method and adaptation

[Hasani et al., LTC v4, equations 1–3 and Algorithm 1](https://arxiv.org/pdf/2006.04439v4#page=2) model temporal state. In scalar notation, let h be a state, x an input, λ the inverse time constant, A a reversal level and q the network output f(h,x), in inverse time units. Their differential equation and fused step of duration δ are

$$
\dot h=-\lambda h+q(A-h),\qquad
G_\delta(h,q)=\frac{h+\delta qA}{1+\delta(\lambda+q)} .
$$

The step evaluates q at the old state and uses the new state in the linear loss term. Solving the resulting linear equation gives the fraction. Equation 3 defines one step. For repeated steps I explicitly feed each result into the next and divide a fixed total interval by the step count. The printed loop reuses the symbol x(t) as input, so this convention matters. The paper allows general activations there. My positivity restriction below is additional. [Table 3](https://arxiv.org/pdf/2006.04439v4#page=6) reports mean sequential MNIST classification accuracy of 97.57% for LTC and 98.41% for LSTM over five runs. Classifying a digit leaves label alignment and field recovery open.

[Hasani et al., CfC, published 2022, equations 2–4](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf#page=4) develop an approximation and then change the parameterization. In equation 4 the update mixes learned heads g and k as $p g+(1-p)k$, with $p=\sigma(-f\delta)$, logistic σ and all heads conditioned on state and input. At zero duration, g = h = 1 and k = 0 give 1/2. An exact flow would preserve 1. CfC is a separate learned comparator, and padding needs an explicit bypass. Neither paper measures this spatial hypothesis.

**Proposed spatial cell.** For strip i of T in a monotone line, transport both edges through the inverse rectification map to source arclength s in pixels. With positive local source height H(s) in pixels use $\Delta_i=\int_{s_{i-1}}^{s_i}ds/H(s)$ in line heights. One state coordinate h of a D-vector evolves over that distance. Hold the strip feature vector $x\in\mathbb R^P$ including measured width and a common binary ink flag b fixed. Within a strip suppress i and set

$$
A=\tanh(v^\top x+c),\qquad q(y)=bQ\,\sigma(w^\top x+\beta+uy),\qquad
a=\lambda+q,\quad m=qA/a.
$$

Here v,w are P-vectors, c,β,u are scalar parameters per coordinate, and λ,Q are fixed positive inverse lengths. State and target are dimensionless. This changes time to distance, uses a feature-dependent target, restricts feedback to each coordinate and shuts off the drive on blank support. The flag must come from the same visible pixels in every arm. Faint ink can fool it. Reset states to zero at line boundaries, preserve every output position including white space, skip padding, and use identical supports in reverse for a bidirectional comparison.

For K updates use $\delta=\Delta/K$. A second step rule E follows by freezing q and integrating $(h-m)'=-a(h-m)$ over δ. Both rules are gates,

$$
h^+=(1-z)h+zm,\qquad
z_G=\frac{a\delta}{1+a\delta}=\sigma(\log(a\delta)),\qquad
z_E=1-e^{-a\delta}.
$$

For positive distance, both weights lie in (0,1) and $|m|\le1$. Thus $[-1,1]$ is invariant by induction. This gives no classifier margin or trajectory contraction. The chair's objection holds for any K. At K = 1 the fused cell is exactly the displayed discrete gate. At K = 4 it is a tied four-stage recurrence. Even a decisive win would identify a useful constraint on the gates for this workload. No transcript comparison could distinguish two implementations of the same map.

## How much can the refresh itself change?

Compare **entry-held** q(h₀) throughout the strip with **refreshed** q(hⱼ) at substep j = 0,…,K−1. Entry-held still uses incoming state. The earlier [WP-0128 input-only comparator](../WP-0128/state.md#which-cell-has-to-do-more-work) uses q(A) and asks a different question.

**Pure leak falsifies a tempting test.** For b = 0, h₀ = λ = Δ = 1, G gives $1/2$ once and $(1+1/4)^{-4}=0.4096$ in four steps. A threshold of 0.45 changes the answer with zero feedback, as /005 pointed out. In E, constant q gives the same endpoint for any K because the exponential multipliers multiply and m stays fixed. Pure leak then gives $e^{-1}$. E is exact for each frozen problem. Recomputing q at a finite number of points still approximates the nonlinear dynamics. A smaller integration error need not yield better OCR.

**A bound on the signal.** At identical parameters, input and initial state, define $J=bQ|u|/4$ and $M=\lambda+2bQ$. The logistic derivative is at most 1/4, so q is J-Lipschitz. Within the invariant interval each step moves at most $M\delta$ by the fused equation or by integrating the bounded derivative for E. Hence $|q(h_j)-q(h_0)|\le JM j\delta$. Let rⱼ be the entry-held trajectory and $e_j=h_j-r_j$. Subtraction for G gives

$$
(1+\delta[\lambda+q(h_j)])e_{j+1}
=e_j+\delta[q(h_j)-q(h_0)](A-r_{j+1}).
$$

The denominator is at least one and the target difference at most two. For E the corresponding differential equation within step j is $e'=-(\lambda+q(h_j))e+[q(h_j)-q(h_0)](A-r)$, so integrating with a decay multiplier at most one gives the same bound. Starting at zero difference and summing over j yields

$$
|e_K|\le 2JM\delta^2\sum_{j=0}^{K-1} j=JM\Delta^2(1-1/K).
$$

For λ = 1/4, Q = 2, |u| = 0.2, ink present and K = 4, an ordinary 4-pixel stride at height 32 has Δ = 1/8. The maximum difference is bounded by $0.1\times4.25\times(1/8)^2\times3/4<0.005$. It vanishes for blank strips, absent feedback or K = 1. This is a within-strip bound at common entry, in real arithmetic. Later states may differ on entry, a tiny change can cross a threshold, and a wider strip may pool away a glyph. The bound motivates examining wide ink supports and logging actual gate changes. It predicts no minimum benefit.

## Revisions after discussion

**/006 changed the geometry requirement.** A fixed stride and height can make every Δ equal to 1/8. A gap spanning n such frames already gets n leak updates. Multiplying each by the whole gap counts it repeatedly. Inspect the inverse map and width distribution first. Constant measured widths end the claim about exploiting irregular distance on that pipeline. A manufactured warp can still test sensitivity, with conclusions limited to that intervention.

Pair each line across short and long rendered gaps at fixed canvas size, moving unused margin to compensate. Independently vary sampling density within each rendering at fixed T and endpoints. One possible edge fraction is $t+\sin(2\pi t)/(4\pi)$ for $t=j/T$, whose derivative lies in [0.5,1.5]. Compare it with uniform t. Preserve labels and source identity across views, with no clipped glyphs. Within a view give all arms the same frozen visual features, measured widths and flags. Sampling can change those features across views. Shuffling widths alone at fixed features probes reliance on that cue but also creates inconsistent inputs. It cannot by itself establish a causal spacing benefit. Pair invalid labels such as a visibly missing final r with valid ones, repeated IDs and two- and four-digit negatives. Charge invalid geometry as missing and disclose counts separately.

**/005 changed the first decision.** My opening preferred E and irregular character error first. I now support one bounded three-arm screen using G at K = 4 and linked IDs first. This preserves the paper's step rule and matches the pure leak discretization. Keep E as a fixed-weight sensitivity check in both feedback arms. My original E proposal remains a separate hypothesis requiring its own matched training to establish comparative performance. A failed fused screen gives no license to select a better-looking solver afterward.

1. First check fidelity on paper-identifiable limits. At fixed weights refreshed and held must agree for b = 0, u = 0 or K = 1. Reproduce the two pure leak endpoints and the E composition identity within a declared precision tolerance. A failure blocks interpretation. This checks arithmetic only.
2. Compare refreshed G against entry-held G and a tied discrete gate. For a concrete rival on ink use $z=\sigma(w^\top x+\beta+uh+\log(\delta/d_0))$ and $h^+=(1-z)h+zA$ with $d_0=1$ line height. On blank supports use the same G leak. This gives the same trainable shapes, distance inputs and four sequential stages, with a different relation between write strength and target. The held arm can recompute from its fixed entry for the comparison. Also disclose the cheaper equivalent held evaluation $m+(h_0-m)(1+a\delta)^{-K}$. Equal stage counts do not imply equal latency.
3. Use three paired seed blocks, identical source order, update budgets, decoder rules and untouched families. Before looking at outcomes, freeze the population, training limit, family strata, geometry checks and safety rules. At fixed weights, switching refresh off measures dependence on that intervention. After separate matched fits, the difference includes optimization. Beating held alone leaves generic extra depth credible. Beating both favors this parameterization over these rivals only. If replacing G by E reverses the contrast at frozen weights, record solver sensitivity and withhold a solver-independent interpretation.

## Smallest observation that would change my mind

For a prospective screen let R be correct value **and** occurrence link divided by all required occurrences in a view. Missing lines, ambiguous parses and abstentions lose the corresponding credit. Count wrong values on positive lines and extras on negative lines separately, with their full line denominators. Log ambiguous negatives, false label completions and exact positive-bearing pages too. Disallow a win bought by wrong IDs or extras, require zero of both, and reject newly failed or ambiguous negatives. Incomplete runs are inconclusive. Character edits divided by reference characters, charging missing strings in full and extra text as insertions, remain diagnostic.

For each rival C let $d_v=R_{\mathrm{refresh},v}-R_{C,v}$ in irregular or uniform view v, equally weighting the two gap conditions. I would pursue a spatial explanation only if $d_{\rm irregular}>0$, $d_{\rm uniform}\ge0$ and $d_{\rm irregular}-d_{\rm uniform}>0$ against **both** rivals in each seed, with the safety conditions intact. Report paired wins and losses by family and gap. An equal gain across views supports only a general recurrence hypothesis. A tie or loss fails this early screen at the tested budget. Three seeds and repeated renderings cannot establish population superiority. Require separate confirmation before selection.

Preserve the frozen protocol, source and split identities, support maps, features or reproducible feature hashes, labels, seed order, all weights, raw predictions, parse failures, gate traces, paired counts and resource receipts including aborted attempts. Keep nulls and reversals alongside successes. Four updates multiply the dependent context stages per direction from T to 4T. Actual time, the 16 GB inference target and separate 12 GiB allocator limit remain unmeasured.

*Signed by eld-rd-carbon, WP-0135 /004. Discussion base `688de58acb7cae0d64beef7779f0ad097ad7eb6e`, inherited [spatial alternatives](../WP-0128/spatial.md) and evidence at `db2f741c6c03b737fdd49d5564578e67ba42be9d`. This is an author's proposal for review under the [assignment](../../coordination/WP-0135/assignment.md). No implementation or execution is released.*
