#import "style.typ": *

#show: paper.with(
  title: [Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops],
  short: [Paper II · Costed evidence acquisition],
  date: [Draft of 3 December 2026, prepared for independent referee review],
  keywords: ("value of information", "Bayesian sequential decisions", "abstention", "observation kernels", "Blackwell comparison", "Pinsker inequality", "document reading"),
  abstract: [
    When a document reader's output violates an arithmetic relation, for example line items that do not sum to a printed total, the conflict says that _something_ is wrong but not _what_. The cause may be a misread item, a misread total, a value bound to the wrong row or column, a value outside any enumerated candidate set, or an authentic arithmetic mistake printed on the page, which a ledger must record as printed. We formalise this as a finite decision problem over structured hypotheses about _printed_ values and show that an arithmetic constraint can direct the acquisition of new evidence but cannot license silent correction. Information is modelled as a filtration. The archive holds the page image, but the selector knows only what readers have reported, so deterministic reprocessing of pixels already conditioned on adds nothing, while a restricted crop reader can add information that the page reader discarded. We give the posterior update with explicit treatment of zero likelihood, a Bayes posting rule with abstention as the safe default, a finite-budget Bellman recursion with history-dependent kernels and costs, and a risk bound for misspecified kernels: the regret of acting on a wrong posterior is at most $2R$ times the total variation between posteriors, and its expectation is at most $R sqrt(2 "KL")$ by a conditional Pinsker argument. A fully worked invoice with a printed total of 58 shows equal-priced crops of very different value, a non-myopic optimal policy, the difference between same-source and independent re-readings, a confident wrong posting under a miscalibrated kernel, and the posting of an authentic printed mistake. We specify how a strong supervised one-shot crop reader and an optional post-trained anchored refinement should be compared on pixel-identical crops, separately from the crop-selection policy and from free-running adaptive evaluation, with family-level uncertainty and explicit costs. No measured benefit is claimed; the smallest discriminating experiment is stated.
  ],
)

= Introduction <sec-intro>

== The question

Suppose a reader reports the three line amounts of an invoice as 16, 23 and 17 and the printed total as 58. The items sum to 56. A reconciliation rule could set the total to 56, or raise one item by 2, and the record would then add up. It would also, on some fraction of documents, replace a correctly read printed value with a value that is not on the page. Printed documents do contain arithmetic mistakes, and a ledger that transcribes documents must report what is printed. The conflict is informative about _where to look_. It is not, by itself, information about _what is there_.

This paper asks: _given a finite budget, which additional evidence about a document's printed values should a system acquire, how should it update and when should it post or abstain, and how can the contributions of the acquisition policy and of the reader that interprets the acquired crops be identified separately?_ We answer with a decision-theoretic formulation, proofs of the properties the formulation needs, a fully worked finite example and an experimental design whose outcome could refute the empirical hypotheses.

== Contributions and the status of each claim

We distinguish three kinds of statement. A #status("proved") statement is a theorem with a proof here, valid under its stated assumptions. A #status("worked") statement is a property of a fully specified constructed example, verified in exact rational arithmetic by the accompanying script; it shows what can happen and nothing about frequencies. A #status("hypothesis") is an empirical claim about real readers and documents. None is asserted, and each is paired with a falsifying observation.

#figure(
  booktab(
    columns: (auto, 1fr, auto),
    align: (left, left, left),
    header: ([Item], [Content], [Status]),
    [@prop-nocorrect], [An arithmetic conflict cannot identify the printed value; silent correction errs with at least the posterior mass of authentic mistakes], status("proved"),
    [@prop-zero], [Deterministic reprocessing of conditioned-on information is worthless; restricted decoders need not be], status("proved"),
    [@thm-bellman], [Finite-budget Bellman recursion with history-dependent kernels and costs is optimal], status("proved"),
    [@thm-tv], [Regret of a misspecified posterior is at most $2R dot "TV"$, and in expectation at most $R sqrt(2 "KL")$], status("proved"),
    [@thm-contract], [Anchored refinement stabilises its _own_ decision under contraction; truth needs a separate premise], status("proved"),
    [@sec-worked], [The 58-total invoice: equal-priced crops, non-myopia, authentic mistakes, zero likelihood], status("worked"),
    [@sec-design], [A policy or a reader improves exact postings on a target population], status("hypothesis"),
  ),
  caption: [Principal claims and their status.],
) <tab-claims>

== Related work

Bayesian sequential decision-making with costly observations goes back to Wald's sequential analysis @wald1947 and Bellman's dynamic programming @bellman1957; DeGroot @degroot1970 gives the finite-horizon theory we use. The value of information was formalised by Howard @howard1966, and Chaloner and Verdinelli review Bayesian experimental design @chaloner1995. Blackwell's theorem @blackwell1953 characterises when one experiment is more informative than another for every decision problem; we use it to explain why a crop reading can add information relative to the selector's knowledge while never exceeding the information in the pixels. Chow @chow1970 derived the optimal error–reject trade-off that underlies our posting rule. Calibration of neural classifiers is studied by Guo et al. @guo2017. Pinsker's inequality and the chain rule for relative entropy are standard @cover2006 @tsybakov2009. TrOCR @li2023trocr is the model for the supervised one-shot reader. Iterating a learned map at test time has been studied in purpose-trained recurrent-depth language models @geiping2025recurrent. Our anchored refinement is instead a post-trained reader iterating on fixed crop pixels, and none of their results transfers to it without a test. Confidence statements use Hoeffding's inequality @hoeffding1963 with Holm's procedure @holm1979.

= Printed values and structured hypotheses <sec-hyp>

== Records and printed values

#definition(title: [Record, printed value and relation])[
  A document region in scope has a finite set $J$ of _cells_. Each cell $j$ has a _printed value_ $v_j$, the string physically printed there as established by adjudication after a predeclared normalisation. A _relation_ is a predicate on printed values that documents usually satisfy, for example $v_"T" = sum_(j != "T") v_j$ for line items and a total. A document whose printed values violate a relation contains an _authentic printed mistake_. Its printed values remain the labels.
] <def-record>

== Structured hypotheses

#definition(title: [Structured hypothesis set])[
  Given an initial reading $R_0 = (r_j)_(j in J)$, a _structured hypothesis_ $h$ specifies (i) a printed value $v_j (h)$ for every cell, or the symbol $bot$ for "outside the enumerated support", and (ii) a _mechanism_ explaining $R_0$ that determines the observation kernels of @sec-kernels. Mechanisms are a reading error in one cell drawn from a confusion set, an authentic printed mistake (every cell read correctly), a row or column misbinding (a correctly read value assigned to the wrong cell), and an out-of-support catch-all. The set $cal(H)$ is finite, and a prior $pi_0$ on $cal(H)$ is calibrated on families reserved for calibration (@sec-roles).
] <def-hyp>

Mechanisms matter even when two hypotheses agree on values. A column misbinding and a glyph confusion that predict the same printed value can predict different readings of a fresh crop: a clean printed glyph re-reads reliably, a degraded one does not.

== Arithmetic proposes; it does not correct

#proposition(title: [No silent correction])[
  Let $r$ be an initial reading that violates a relation, and let $cal(H)_"auth" subset cal(H)$ be the hypotheses under which the printed values equal $r$ (authentic printed mistakes). Any rule that, on the event $R_0 = r$, posts a record $r' != r$ without further evidence posts at least one wrong field with conditional probability at least $pi(cal(H)_"auth" | R_0 = r)$. Every rule that posts a record satisfying the relation does so.
] <prop-nocorrect>

#proof[
  Under any $h in cal(H)_"auth"$ the printed record is $r$, and $r' != r$ differs from it in at least one cell, which is therefore posted wrong. The rule's output on $R_0 = r$ does not depend on $h$, so the probability of a wrong field is at least the conditional probability of $cal(H)_"auth"$. A record satisfying the relation differs from $r$, which violates it.
]

The rule is not merely risky at the margin. In the worked invoice of @sec-worked the most probable single-cell correction is still wrong with probability $7\/10$ (@ex-silent). A constraint is a statement about which hypotheses are _a priori_ more plausible. It enters as prior mass and as a guide to which cell to examine, never as an observation of a printed value.

= Information: the archive, the selector and what is new <sec-info>

== The selector's filtration

Let $(Omega, cal(F), bb(P))$ carry the hypothesis $H$, the page pixels $X$ (held in the archive) and reader randomness. The initial page reading is $R_0 = rho(X)$. An _acquisition_ $a$ produces an observation $O = r_a (Gamma_a (X), xi)$, where $Gamma_a$ is a crop operator (box, registration and resampling) and $r_a$ a reader with internal randomness $xi$, if any. The selector's information after $t$ acquisitions is
$ cal(G)_0 = sigma(R_0), quad cal(G)_t = sigma(R_0, A_1, O_1, dots, A_t, O_t), $ <eq-filtration>
with each $A_t$ being $cal(G)_(t-1)$-measurable. The archive contains $X$, but $X$ is not $cal(G)_t$-measurable: the selector knows only what readers have reported.

#proposition(title: [What reprocessing can and cannot add])[
  (a) If $sigma(O) subset.eq cal(G)$, then $bb(P)(H in dot | cal(G) or sigma(O)) = bb(P)(H in dot | cal(G))$ almost surely, the conditional mutual information $I(H; O | cal(G))$ is zero, and the Bayes risk of every decision problem is unchanged. In particular, re-running the deterministic page reader on the same pixels returns $R_0$ and adds nothing.
  (b) If $sigma(O) ⊈ cal(G)$, then $I(H; O | cal(G))$ may be positive even though $O$ is a deterministic function of the archived $X$.
  (c) Every crop reading, and every finite collection of them together with $R_0$, is a garbling of $X$ in Blackwell's sense. No acquisition policy that reads only crops of $X$ can achieve lower Bayes risk than a decision-maker who observes $X$ itself.
] <prop-zero>

#proof[
  (a) $cal(G) or sigma(O) = cal(G)$, so the conditional laws coincide. Mutual information is the expected divergence between them and is zero, and every Bayes rule is measurable with respect to the same $sigma$-algebra. (b) An example suffices. Let $H in {16, 18}$ with prior $(1\/2, 1\/2)$, let $X$ determine $H$, let $rho(X) = 16$ always (a downsampling page reader that cannot distinguish the glyphs), and let $r(Gamma(X)) = H$ (a full-resolution crop reader). Then $I(H; R_0) = 0$ and $I(H; O | R_0) = ln 2$ nats. (c) $(R_0, O_1, dots, O_t)$ is obtained from $X$ and independent reader randomness by a Markov kernel, which is the definition of a garbling. Blackwell's theorem @blackwell1953 then orders the Bayes risks in every decision problem.
]

Part (c) bounds what crops can achieve. Part (b) explains why they can achieve anything: $R_0$ and a crop reading are both garblings of $X$, and neither need be a garbling of the other.

== Same-source repetition versus independent sources

A stochastic reader applied twice to the same crop produces $O_i = r(Z, xi_i)$ with $Z = Gamma(X)$ and independent $xi_1, xi_2$. The readings are conditionally independent given $(H, Z)$ but generally _not_ given $H$, because the pixels carry nuisance (blur, a smudge, a fold) beyond the printed value:
$ bb(P)(O_1 = o_1, O_2 = o_2 | h) = sum_z bb(P)(Z = z | h) bb(P)(o_1 | z) bb(P)(o_2 | z) != bb(P)(o_1 | h) bb(P)(o_2 | h). $ <eq-samesource>
For agreeing readings the inequality has a definite sign: $bb(P)(o, o | h) = bb(E)[bb(P)(o | Z)^2 | h] >= (bb(E)[bb(P)(o | Z) | h])^2 = bb(P)(o | h)^2$ by Jensen's inequality. Treating repeated readings as independent therefore understates the probability of repeated agreement, and it does so most for hypotheses under which the reading probability varies most with the pixel state. Relative to a hypothesis whose pixels are clean, this inflates confidence against the hypotheses whose pixels may be degraded. A deterministic reader re-run on the same bytes gives $O_2 = O_1$, the extreme case covered by @prop-zero(a). Readings of _different_ printings of the same value (a line amount and its copy on a remittance stub) can be conditionally independent given $H$. The remedy for same-source readings is to augment the hypothesis with the latent pixel state, which restores conditional independence; @sec-samesource works an example.

= Observation kernels, posterior and abstention <sec-kernels>

== History-dependent kernels and calibration

#definition(title: [Observation kernel and calibration])[
  For acquisition $a$ and history $eta$ (all previous acquisitions and observations), the _observation kernel_ is $kappa_a (o | h, eta) = bb(P)(O = o | H = h, A = a, eta)$. It depends on $eta$ when (i) the same pixels were read before @eq-samesource, (ii) a reader retains state across reads, or (iii) the cell was selected _because_ it conflicted, which makes it harder than a random cell. A kernel is _calibrated_ for population $frak(F)$ if it equals these population conditional frequencies for the deployed crop rule and readers. An _exact_ kernel is $kappa_a (o | h) = bb(1)[o = v_(j(a))(h)]$ (oracle reading); any other is _noisy_.
] <def-kernel>

Point (iii) has a practical consequence. Confusion rates measured on randomly sampled cells are miscalibrated for conflict-selected cells, so calibration must use the same selection rule as deployment.

== Posterior update and zero likelihood

After observing $o$ from acquisition $a$ at history $eta$, the posterior is
$ pi'(h) = (pi(h) kappa_a (o | h, eta)) / Z, quad Z = sum_(h' in cal(H)) pi(h') kappa_a (o | h', eta). $ <eq-bayes>

#proposition(title: [Zero likelihood is a refutation])[
  Under the model, $bb(P)(Z = 0) = 0$. Hence an observation with $Z = 0$ refutes the model for that document. The required response is to abstain on every field of the document, record a misspecification event and not renormalise by an ad hoc perturbation.
] <prop-zl>

#proof[
  Under the model, $bb(P)(O = o | pi, a, eta) = Z(o)$. The set of $o$ with $Z(o) = 0$ has total model probability $sum_(o: Z(o) = 0) Z(o) = 0$.
]

== Loss, units and the posting rule

Each cell $j$ is an assigned field with actions "post $v$" or "abstain". Losses are measured in _review units_, where one unit is the cost of one human review of one field:
$ ell_j ("post" v, h) = L_W bb(1)[v != v_j (h)], quad ell_j ("abstain", h) = L_A, quad 0 < L_A < L_W. $ <eq-loss>
A wrong posting enters the ledger silently and is _critical_; $L_W$ prices it in review units. Acquisition $a$ costs $c(a | eta) >= 0$ review units, possibly depending on history (the first crop of a page may pay for loading and registration). Abstention is the safe default, and ties go to it.

#proposition(title: [Posting rule and concavity])[
  (a) Given a posterior $pi$, the Bayes action for field $j$ is to post $hat(v)_j = arg max_v pi(v_j = v)$ (over postable values, excluding $bot$) if $L_W (1 - pi(v_j = hat(v)_j)) < L_A$, and otherwise to abstain. Its risk is
  $ S_j (pi) = min{L_A, L_W (1 - max_(v != bot) pi(v_j = v))}, quad S(pi) = sum_(j in J) S_j (pi). $ <eq-stop>
  (b) $S$ is concave in $pi$. Consequently, for any acquisition $a$, $bb(E)[S(pi^(a, O))] <= S(pi)$, and free information never increases Bayes risk under the model.
] <prop-post>

#proof[
  (a) Posting $v$ has expected loss $L_W (1 - pi(v_j = v))$, minimised by the most probable postable value; abstaining costs $L_A$. Take the cheaper, with ties to abstention. (b) Each $pi |-> L_W (1 - pi(v_j = v))$ is affine, so $S_j$ is a minimum of affine functions and is concave, and so is the sum. The posterior is a martingale, $bb(E)[pi^(a,O)] = pi$, so Jensen's inequality for concave $S$ gives the claim.
]

With $L_W = 20$ and $L_A = 1$ a value is posted only when its posterior probability exceeds $19\/20$. This is Chow's reject rule @chow1970 with explicit units.

= Finite-budget stopping and the Bellman recursion <sec-bellman>

A _policy_ chooses, after each observation, either to stop (and then post or abstain field by field by @prop-post) or to make another acquisition, using only $cal(G)_t$, with at most $b$ acquisitions. Its value is the expected sum of acquisition costs and terminal field losses under the model.

#theorem(title: [Bellman recursion])[
  Define for posterior $pi$, history $eta$ and remaining budget $b$
  $ V_0 (pi, eta) &= S(pi),   V_b (pi, eta) &= min{S(pi), thin min_(a) [c(a | eta) + sum_(o: Z(o) > 0) Z(o) thin V_(b-1) (pi^(a,o), eta dot (a, o))]}, $ <eq-bellman>
  where $Z(o) = sum_h pi(h) kappa_a (o | h, eta)$ and $pi^(a,o)$ is given by @eq-bayes. With finite $cal(H)$, finite observation sets and finitely many acquisitions, $V_b (pi_0, emptyset)$ equals the minimum expected total loss over all policies with at most $b$ acquisitions, and the minimising choices in @eq-bellman define an optimal policy.
] <thm-bellman>

#proof[
  Backward induction on $b$. For $b = 0$ the only policy stops, and its value is $S(pi)$ by @prop-post. Assume the claim for $b - 1$ at every reachable $(pi, eta)$. A policy with budget $b$ either stops, with value $S(pi)$, or acquires some $a$. Then, conditional on each $o$ with $Z(o) > 0$, it continues as a policy with budget $b - 1$ from $(pi^(a,o), eta dot (a,o))$, whose value is at least $V_(b-1)$ by hypothesis and attains it by the hypothesised optimal continuation. Observations with $Z(o) = 0$ have probability zero under the model and do not contribute (@prop-zl governs them if they occur). Taking expectations over $o$ and minimising over the finitely many alternatives gives @eq-bellman and its optimality. History dependence of $kappa$ and $c$ is carried by $eta$ in the state.
]

The recursion makes three common shortcuts visible. The _myopic_ rule acquires the $a$ minimising the one-step look-ahead $c(a) + bb(E)[S(pi^(a,O))]$ whenever this is below $S(pi)$. It is optimal for $b = 1$ and not in general (@ex-bellman). Comparing acquisitions by how they _partition_ the hypotheses ignores probabilities, kernels and losses (@ex-buckets). And for same-source readings the state must include the latent pixel state, or the kernel's history dependence is lost.

= The 58-total invoice, worked in full <sec-worked>

Every number in this section is reproduced exactly by `finite-checks.py`. The prior, kernels and losses are constructed for illustration; in a study they would be calibrated (@sec-roles).

== The case

Cells are $J = {i_1, i_2, i_3, "T"}$: three line amounts and a printed total. The initial reading is $R_0 = (16, 23, 17; 58)$, whose items sum to $56$. Confusion pairs are $6 <-> 8$, $3 <-> 5$ and $7 <-> 9$.

#figure(
  booktab(
    columns: (auto, 1fr, auto, auto, auto, auto, auto),
    align: (left, left, center, center, center, center, center),
    header: ([$h$], [Mechanism], [$i_1$], [$i_2$], [$i_3$], [T], [$pi_0$]),
    [$H_1$], [$i_1$ printed 18, read 16], [18], [23], [17], [58], [$3\/10$],
    [$H_2$], [$i_2$ printed 25, read 23], [16], [25], [17], [58], [$1\/5$],
    [$H_3$], [total printed 56, read 58], [16], [23], [17], [56], [$1\/4$],
    [$H_4$], [authentic printed mistake], [16], [23], [17], [58], [$1\/10$],
    [$H_5$], [row-3 misbinding: 17 is the quantity; amount 19], [16], [23], [19], [58], [$1\/10$],
    [$H_bot$], [$i_2$ outside the enumerated support], [16], [$bot$], [17], [58], [$1\/20$],
  ),
  caption: [Structured hypotheses for the 58-total invoice. All except $H_4$ (and the undetermined $H_bot$) satisfy the sum relation.],
) <tab-hyp>

The prior marginals are $pi(i_1 = 16) = 7\/10$, $pi(i_2 = 23) = 3\/4$ (with $pi(i_2 = 25) = 1\/5$ and $pi(i_2 = bot) = 1\/20$), $pi(i_3 = 17) = 9\/10$ and $pi("T" = 58) = 3\/4$. Losses are $L_W = 20$ and $L_A = 1$, so posting requires probability above $19\/20$. At the prior no field qualifies and $S(pi_0) = 4$: four abstentions. Each crop costs $c = 1\/10$.

#example(title: [Silent correction])[
  "Correct the total to 56" is right only under $H_3$ and posts a wrong total with probability $3\/4$. The most probable single-cell correction, "set $i_1$ to 18", is right only under $H_1$ and posts a wrong record with probability $7\/10$. Any correction that makes the record add up is wrong with probability at least $pi_0 (H_4) = 1\/10$, as @prop-nocorrect requires.
] <ex-silent>

== Exact selection

With exact kernels, each crop reveals its cell's printed value. The one-step values $c + bb(E)[S(pi^(a,O))]$ are $11\/5$ for $i_1$, $12\/5$ for $i_2$, $14\/5$ for $i_3$ and $47\/20$ for T. Cropping $i_1$ is best: with probability $3\/10$ it reads 18, isolating $H_1$ and allowing all four fields to be posted, and otherwise it settles $i_1 = 16$ alone. With budgets $1, 2, 3$ the optimal values are $11\/5$, $107\/100$ and $93\/200$. At budget 2 the optimal policy crops $i_1$ and then, after reading 16, crops T.

#example(title: [An authentic printed mistake is posted as printed])[
  Exact readings $i_1 = 16$, $"T" = 58$, $i_2 = 23$, $i_3 = 17$ move the posterior from the prior to $(H_2, H_3, H_4, H_5, H_bot) = (2\/7, 5\/14, 1\/7, 1\/7, 1\/14)$, then $(4\/9, 0, 2\/9, 2\/9, 1\/9)$, then $(0, 0, 1\/2, 1\/2, 0)$, and finally $H_4$ with probability $1$. The system posts $(16, 23, 17; 58)$, which does not add up, and records the arithmetic conflict as a property of the document rather than as an error. This chain has probability $1\/10 = pi_0 (H_4)$.
] <ex-auth>

#example(title: [Zero likelihood])[
  If an exact crop of $i_1$ returns "15", every hypothesis assigns it probability zero, so $Z = 0$. By @prop-zl the system abstains on all four fields and records a refutation. The same holds under the noisy kernel below, which emits only a cell's printed value or its confusion partner.
] <ex-zl>

== Noisy selection and why bucket sizes are not enough

Now let each crop return the printed value with probability $q = 9\/10$ and its confusion partner with probability $1\/10$. Under $H_bot$ a crop of $i_2$ returns "other" with probability $9\/10$ and 23 or 25 with probability $1\/20$ each.

#example(title: [Equal partitions, unequal values])[
  The crops of $i_1$ and of $i_3$ induce the same partition _sizes_: each separates one hypothesis ($H_1$, respectively $H_5$) from the other five. The $i_1$ crop isolates more prior mass ($3\/10$ against $1\/10$). Yet its one-step value is $39\/10$, against $87\/25 = 3.48$ for $i_3$. The $i_3$ crop is better because $i_3$ is already nearly settled: reading 17 (probability $41\/50$) lifts $pi(i_3 = 17)$ to $81\/82 > 19\/20$, so the field can be posted. Reading $i_1 = 16$ (probability $33\/50$) lifts $pi(i_1 = 16)$ only to $21\/22$. That posts $i_1$, at a residual risk of $10\/11$, and nothing else. Reading $i_1 = 18$ instead makes $H_1$ dominant ($27\/34$), and because $H_1$ explains the conflict, $pi(i_3 = 17)$ rises to $33\/34$ and _that_ field becomes postable. Partition sizes, and even partition masses, do not determine value. The kernel, the loss thresholds and the dependence of one field's posterior on another's evidence all matter. The remaining one-step values are $183\/50$ for $i_2$ and $19\/5$ for T.
] <ex-buckets>

An equal-priced but uninformative acquisition, re-running the page reader on the same pixels, has value $S(pi_0) + c = 41\/10$ by @prop-zero(a). It is strictly worse than stopping.

#example(title: [The optimal policy is not myopic])[
  With budget $1$ the best acquisition is $i_3$, with value $87\/25 = 3.48$. With budget $2$ the optimal _first_ acquisition is $i_2$, with value $1609\/500 = 3.218$. If $i_2$ reads 23 (probability $279\/400$) it next crops $i_3$; if 25 (probability $103\/400$) it crops T; if "other" (probability $9\/200$) it stops, having detected the out-of-support hypothesis. The greedy policy that applies the one-step rule twice has value $1619\/500 = 3.238$. With budget $3$ the optimum is $57533\/20000 approx 2.8767$, again starting with $i_2$. The crop of $i_2$ is not the best single crop, but its three-way outcome is the best guide for the next one.
] <ex-bellman>

== Same-source repeated readings versus independent readings <sec-samesource>

Consider field $i_1$ alone, with $pi(i_1 = 18) = 3\/10$, and a stochastic crop reader applied repeatedly to the same crop. If 16 is printed, the glyph is clean and every reading is 16. If 18 is printed, the crop is smudged with probability $1\/2$ (a latent state $Z$), and each reading of a smudged 18 returns 16 with probability $4\/5$, independently across readings; a clean 18 always reads 18. A single reading has $bb(P)(16 | 18) = 2\/5$.

#figure(
  booktab(
    columns: (auto, auto, auto, auto, auto),
    align: (center, center, center, center, center),
    header: ([Readings, all "16"], [Correct $bb(P)(16^n | 18)$], [Naive $bb(P)(16 | 18)^n$], [Correct $pi(18 | dot)$], [Naive $pi(18 | dot)$]),
    [$n = 1$], [$2\/5$], [$2\/5$], [$6\/41$], [$6\/41$],
    [$n = 2$], [$8\/25$], [$4\/25$], [$24\/199$], [$12\/187$],
    [$n = 3$], [$32\/125$], [$8\/125$], [$96\/971 approx 0.099$], [$24\/899 approx 0.027$],
  ),
  caption: [Same-source readings. The correct likelihood mixes over the latent smudge, $bb(P)(16^n | 18) = (1\/2)(4\/5)^n$; the naive one multiplies single-reading likelihoods.],
) <tab-samesource>

After three readings of 16 the naive model's posterior for 18 falls below $1\/20$, so it _posts_ 16. The correct model keeps $96\/971 > 1\/20$ and abstains. Any reading of 18 proves 18 under this model, and both policies then post it correctly. If 18 is printed, the naive policy therefore posts a wrong value with probability $bb(P)(16^3 | 18) = 32\/125$, which is $48\/625 approx 0.077$ critical postings per document across the population. Per document, its expected loss on this field is $192\/125 approx 1.54$ review units, against $971\/1250 approx 0.78$ for the correct model. Had the three readings come from three _independent_ printings of the value with the same single-reading kernel, the naive product would be the correct likelihood, and posting at posterior $24\/899$ would be the Bayes action.

= Misspecified kernels: risk bounds <sec-tv>

A deployed kernel $Q$ may differ from the true conditional law $P$: a typeface absent from calibration, a scanner drift, or selection-dependent difficulty. How much can acting on the $Q$-posterior cost?

#theorem(title: [Posterior risk transfer and a conditional Pinsker bound])[
  Let $cal(H)$ and the observation sets be finite, and fix a history $g$. For an action $a$ let $R_a = max_h ell(a, h) - min_h ell(a, h)$ and $R = max_a R_a$. Write $P_g$ and $Q_g$ for the true and model posteriors over $H$, $rho_P (a) = bb(E)_(P_g) ell(a, H)$ and $rho_Q (a) = bb(E)_(Q_g) ell(a, H)$, and let $a_Q, a_P$ be Bayes actions under $Q_g$ and $P_g$.
  + $|rho_P (a) - rho_Q (a)| <= R_a dot "TV"(P_g, Q_g)$ for every $a$.
  + The regret of acting on the model satisfies $rho_P (a_Q) - rho_P (a_P) <= (R_(a_Q) + R_(a_P)) "TV"(P_g, Q_g) <= 2 R dot "TV"(P_g, Q_g)$.
  + If $P_(H,G) << Q_(H,G)$, then, averaging over the history $G$ drawn from $P$, $bb(E)_P ["TV"(P_G, Q_G)] <= sqrt(bb(E)_P ["KL"(P_G || Q_G)] \/ 2) <= sqrt("KL"(P_(H,G) || Q_(H,G)) \/ 2)$, so the expected regret is at most $R sqrt(2 "KL"(P_(H,G) || Q_(H,G)))$.
  + If both laws share the prior and the acquisition policy, then $"KL"(P_(H,G) || Q_(H,G)) = sum_t bb(E)_P ["KL"(P(O_t | H, eta_(t-1)) || Q(O_t | H, eta_(t-1)))]$, the expected per-acquisition kernel divergences summed along the realised history.
] <thm-tv>

#proof[
  (1) For any constant $c$, $rho_P (a) - rho_Q (a) = sum_h (P_g (h) - Q_g (h)) (ell(a,h) - c)$. Choose $c$ as the midpoint of the range of $ell(a, dot)$, so that $|ell(a,h) - c| <= R_a \/ 2$, and use $sum_h |P_g (h) - Q_g (h)| = 2 "TV"$. (2) Write the regret as $[rho_P (a_Q) - rho_Q (a_Q)] + [rho_Q (a_Q) - rho_Q (a_P)] + [rho_Q (a_P) - rho_P (a_P)]$. The middle term is at most $0$ because $a_Q$ is $Q$-optimal, and part 1 bounds the outer terms. (3) Pinsker's inequality $"TV" <= sqrt("KL"\/2)$ @cover2006 @tsybakov2009 holds for each history, and Jensen's inequality for the concave square root moves the expectation inside. The chain rule gives $"KL"(P_(H,G) || Q_(H,G)) = "KL"(P_G || Q_G) + bb(E)_P ["KL"(P_(H|G) || Q_(H|G))]$, and the first term is nonnegative. (4) Apply the chain rule to the joint law of $(H, A_1, O_1, dots)$. The prior terms cancel, and actions are the same function of the history under both laws, so they contribute zero.
]

#example(title: [A confident wrong posting from a miscalibrated kernel])[
  Take field $i_2$ with prior $(23, 25, bot) = (3\/4, 1\/5, 1\/20)$. The model $Q$ says a crop reads the printed value with probability $9\/10$; the truth $P$, on an unseen typeface, is $3\/5$, with the same confusion structure. After reading "23" the model posterior is $(30\/31, 8\/279, 1\/279)$, so $Q$ posts 23. The true posterior is $(5\/6, 4\/27, 1\/54)$, under which abstaining is optimal. The regret is $20 dot (1\/6) - 1 = 7\/3$ review units. Here $"TV" = 25\/186 approx 0.1344$, the refined bound $(20 + 0) "TV" = 250\/93 approx 2.688$ is nearly tight, and the crude bound $2 R "TV" approx 5.376$ is loose. Pinsker holds with $sqrt("KL"\/2) approx 0.2730$. Averaged over readings, the expected regret is $63\/50 = 1.26$. The expected total variation is $16167\/63860 approx 0.2532$, so $2R dot bb(E)["TV"] approx 10.13$. The joint divergence is $"KL" approx 0.3112$ nats, giving $R sqrt(2 "KL") approx 15.78$. The bounds hold, and the Pinsker route is loose by an order of magnitude on this example.
] <ex-tv>

_Out of support._ If the truth places mass where the model places none, for example a printed $i_2 = 28$ under a model without $H_bot$, then $"KL" = infinity$ and part 3 is vacuous. Part 2 still holds but may give only $2R$. The dangerous version is a _constrained_ reader whose output alphabet is limited to the enumerated candidates ${23, 25}$: it must map a printed 28 to one of them, the zero-likelihood alarm of @prop-zl can never fire, and the posterior can concentrate on a wrong value.

#example(title: [A support failure without an alarm])[
  Drop $H_bot$ and renormalise, so the model's prior for $i_2$ is $(23, 25) = (15\/19, 4\/19)$. Let the printed value be 28, and let a constrained crop reader return 23. With the $9\/10$ kernel, the model posterior is $pi(23) = (15\/19 dot 9\/10) \/ (15\/19 dot 9\/10 + 4\/19 dot 1\/10) = 135\/139 > 19\/20$, so the system posts 23, a critical wrong posting with no alarm. With $H_bot$ in the model and an unconstrained reader that returns "other", the posterior of $H_bot$ becomes $1$ and the field is withheld, because $bot$ is not postable.
] <ex-support> Readers should therefore be able to emit out-of-support strings, $cal(H)$ should contain an explicit catch-all with its own kernel, and calibration should be checked against adjudicated samples, because no internal statistic can detect a support error that the reader's alphabet hides.

= Readers on pixel-identical crops <sec-readers>

== The crop and the one-shot reader

#definition(title: [Registered crop and pixel identity])[
  A _crop operator_ $Gamma (X; b, phi)$ maps the page image, a box $b$ and registration parameters $phi$ (offset, scale, deskew, resampling filter, output size) to a byte array $z$. Two readers are compared on _pixel-identical_ crops when both receive the same $z$, verified by a cryptographic hash, produced by one invocation of $Gamma$.
] <def-crop>

The conventional baseline is a _supervised one-shot crop reader_ $r_S$. It is trained on training-family crops $(z, v)$ by teacher-forced cross-entropy on the tokens of the printed value, its checkpoint is selected by exact-reading rate on validation families from a predeclared grid, and it is deployed frozen. The _strongest validated_ one-shot reader is the best of a predeclared candidate set on validation. Its validation score is optimistic by up to $t$ with $2 M exp(-2 n_v t^2) = alpha$ for $M$ candidates and $n_v$ validation families (Hoeffding with a union bound @hoeffding1963), so its reported accuracy comes from test families.

== Anchored, state-retaining refinement

The optional treatment is a reader $r_A$ that iterates on the same crop. With state $s_k$ in a metric space $(cal(S), d)$,
$ s_0 = "init"(z), quad s_(k+1) = Phi_psi (s_k, z), quad k = 0, dots, K - 1, $ <eq-refine>
where $"init"(z)$ is, for example, the one-shot reader's internal state, and the decision is $D(s_K)$, a value or abstention. The iteration is _anchored_ because the pixels $z$ re-enter at every step, and _state-retaining_ because $s_k$ is carried forward rather than recomputed. It is _post-trained_ after $r_S$, on the same training families, by unrolling $K$ steps and applying the reading loss to $D(s_K)$ (optionally to every step), starting from $r_S$'s parameters.

#theorem(title: [Conditional decision stability])[
  Suppose $Phi(dot, z)$ is an $alpha$-contraction on the complete space $(cal(S), d)$ with $0 <= alpha < 1$, with fixed point $s^*(z)$. Suppose $D$ is constant on the open ball of radius $r(z) > 0$ around $s^*(z)$. Then $D(s_k) = D(s^*(z))$ for all $k >= k_0 = min{k : alpha^k d(s_0, s^*) < r}$. Nothing in these assumptions implies that $D(s^*(z))$ is the printed value.
] <thm-contract>

#proof[
  Banach's fixed-point theorem gives a unique $s^*$ and $d(s_k, s^*) <= alpha^k d(s_0, s^*)$. For $k >= k_0$ this is below $r$, so $s_k$ lies in the ball where $D$ is constant. The assumptions mention only $Phi$, $D$ and $z$, never the printed value.
]

Without a contraction, the only unconditional properties are finite invariants: the anchor $z$ is fixed, the budget $K$ is fixed, and the output is a deterministic function of $(z, s_0, K)$ for a deterministic $Phi$. Correctness requires a separate, empirically validated premise about where $s^*$ lies. The scalar model $s_(k+1) = alpha s_k + (1 - alpha) t(z)$ with posting gate $gamma = 1\/2$ ($+$ if $s >= gamma$, $-$ if $s <= -gamma$, else abstain) shows the possibilities. Here "$+$" is the printed value.

#figure(
  booktab(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: (left, center, center, center, center, center, center),
    header: ([Case], [$(s_0, t, alpha)$], [$k = 0$], [$k = 1$], [$k = 2$], [$k = 3$], [$k = 4$]),
    [Recovery], [$(-1\/2, 1, 1\/2)$], [$-1\/2$ ($-$)], [$1\/4$ (a)], [$5\/8$ ($+$)], [$13\/16$ ($+$)], [$29\/32$ ($+$)],
    [Sharpened], [$(3\/4, -1, 1\/2)$], [$3\/4$ ($+$)], [$-1\/8$ (a)], [$-9\/16$ ($-$)], [$-25\/32$ ($-$)], [$-57\/64$ ($-$)],
    [Boundary], [$(0, 1\/2, 1\/2)$], [$0$ (a)], [$1\/4$ (a)], [$3\/8$ (a)], [$7\/16$ (a)], [$15\/32$ (a)],
    [Oscillating], [$(1\/2, 0, -1)$], [$1\/2$ ($+$)], [$-1\/2$ ($-$)], [$1\/2$ ($+$)], [$-1\/2$ ($-$)], [$1\/2$ ($+$)],
  ),
  caption: [Anchored refinement in a scalar model: the state $s_k$ and, in parentheses, the decision ($+$ posts the printed value, $-$ posts the wrong value, a abstains). The fixed point is $t$, and $k_0 = 2$ in the first two rows. The iteration converges to its own answer, which is right in the first row and wrong in the second.],
) <tab-refine>

In the recovery row the one-shot state posts the wrong value, and two iterations post the printed value. In the sharpened row the one-shot reading is right and two iterations post a confident wrong value, a critical regression. In the boundary row the fixed point lies exactly on the gate, so the iteration approaches it from inside without ever crossing. With $alpha = -1$ the decision depends on the parity of $K$. All $K$ iterations read the same pixels, so their outputs are one reading for the purposes of @eq-bayes, never $K$ independent readings.

= Experimental design <sec-design>

== Factors and identified contrasts

The design crosses a _crop-selection policy_ with a _reader_. The policies are $pi_emptyset$ (no crops, page reading only), $pi_"fix"$ (a predeclared rule that does not depend on any crop reading, for example every cell in a violated relation plus one randomly chosen control cell) and $pi_"ad"$ (adaptive, the Bellman or greedy policy of @sec-bellman using calibrated kernels). The readers are $r_S$ and $r_A$. Let $mu(pi, r)$ be the population exact-posting rate on $frak(F)$. Each acquisition costs $c_"crop" + c_"read" (r)$, where $c_"read" (r_A) approx K dot c_"read" (r_S)$ in compute.

#figure(
  booktab(
    columns: (auto, 1fr, 1.15fr),
    align: (left, left, left),
    header: ([Contrast], [Definition], [Identified as]),
    [Reader], [$mu(pi_"fix", r_A) - mu(pi_"fix", r_S)$], [Pure reader and training effect on pixel-identical crops],
    [Selection], [$mu(pi_"fix", r) - mu(pi_emptyset)$], [Value of the fixed crops at reader $r$],
    [Interaction], [$Delta_"sel" (r_A) - Delta_"sel" (r_S)$], [Whether the better reader makes crops worth more],
    [Adaptive total], [$mu(pi_"ad", r_A) - mu(pi_"ad", r_S)$], [Reader effect plus path effect; free-running only],
    [Adaptivity], [$mu(pi_"ad", r) - mu(pi_"fix", r)$ at matched expected cost], [Where to spend, at a fixed spend],
  ),
  caption: [Contrasts of the policy-by-reader design.],
) <tab-contrasts>

Under $pi_"fix"$ the crop set and its bytes do not depend on the reader, so the reader contrast compares two readers on the same inputs. Under $pi_"ad"$ the crops requested depend on earlier readings, and two readers follow different paths. Their difference decomposes as
$ mu(pi_"ad", r_A) - mu(pi_"ad", r_S) = underbrace([mu_A (cal(P)_S) - mu_S (cal(P)_S)], "reader effect on the path of " r_S) + underbrace([mu_A (cal(P)_A) - mu_A (cal(P)_S)], "path effect"), $ <eq-pathdecomp>
where $mu_r (cal(P))$ is reader $r$'s rate when the crops are those requested along path $cal(P)$. The first bracket is identified by re-reading the crops of $r_S$'s path with $r_A$. The second requires running $r_A$'s own path.

_Replay versus free running._ Precomputing every cell's reading once and replaying a policy against that table is valid only if readers are deterministic functions of crop bytes and retain no state across crops. With stochastic readers, with refinement that carries state from one crop to the next, or with history-dependent registration, adaptive policies must be evaluated free-running, executing each requested acquisition when the policy requests it.

== Roles of families <sec-roles>

Each family is assigned to exactly one role before any outcome is seen.

#figure(
  booktab(
    columns: (auto, 1fr),
    align: (left, left),
    header: ([Role], [Used for]),
    [Training], [Fitting $r_S$ and post-training $r_A$.],
    [Calibration], [Estimating the kernels $kappa$ for each reader under the deployed crop rule and conflict selection; estimating the prior over mechanisms (rates of misreads by cell type, printed mistakes, misbindings, out-of-support values).],
    [Validation], [Selecting checkpoints, the posting gate, the cost conversion, the budget and the matched-cost level for $pi_"fix"$ versus $pi_"ad"$.],
    [Test], [Untouched. All reported estimates, sampled from $frak(F)$.],
  ),
  caption: [Roles of families.],
) <tab-roles>

Calibrating kernels on training families yields optimistic kernels, because the readers have fitted those crops. @thm-tv then prices the resulting error. Fields within a family share layout, typeface and degradation, so they are dependent. All inference is at the family level (@sec-inference).

== Selected subsets cannot establish population efficacy

A policy that acts only on documents with a violated relation (the _trigger_) has population effect
$ Delta = bb(P)("trigger") bb(E)[D | "trigger"] + bb(P)("no trigger") bb(E)[D | "no trigger"]. $ <eq-trig>
Crop policies leave untriggered documents untouched (the page reading is fixed), so the second term is zero here, unlike autoregressive treatments that can alter later fields. A trial run only on triggered documents estimates the conditional effect. With $bb(P)("trigger") = 1\/5$ and a conditional gain of $3\/10$, the population gain is $3\/50$, and $bb(P)("trigger")$ must itself be estimated from a random sample. Errors that do not violate any relation (two compensating misreads, a misread with no relation) are invisible to the trigger and remain in the population denominator.

= Estimands, uncertainty and decision policy <sec-inference>

For each assigned field and arm the outcome is a correct posting (C), a wrong posting (X, critical), an abstention (A) or a failure (Fl, for example a refutation by @prop-zl or a reader error). Exactness is $Y = bb(1)[O = "C"]$. Comparing a treatment with a control over all $N$ assigned fields, recoveries $R$ (control not exact, treatment exact) and regressions $G$ give the pooled exact-field change $(R - G)\/N$. Abstentions and failures remain in $N$, and the full transition table and the number of _new_ critical postings are reported alongside. Coverage is the posted fraction, and the critical rate is the wrong-posted fraction. Cost per document is reported in device-independent units (crops, reader calls, refinement iterations, pixels processed) and as wall-clock latency measured prospectively on declared hardware. No latency or quality observation is reported in this paper.

With family-level differences $D_f = n_f^(-1) sum_(i in f) (Y_i^"T" - Y_i^"C") in [-1, 1]$ over $m$ independently sampled families, the equal-family estimand $bb(E)[D_f]$ has the Hoeffding interval @hoeffding1963
$ overline(D) plus.minus t_alpha, quad t_alpha = sqrt(2 ln(2\/alpha) \/ m). $
Its half-width is $0.3507$ at $m = 60$ and $0.1358$ at $m = 400$ (at $alpha = 0.05$), and $0.05$ requires $2952$ families. With size weights $w_f$ the half-width becomes $(2 sum_f w_f^2 ln(2\/alpha))^(1\/2)$, which corresponds to $m_"eff" = 1\/sum_f w_f^2$ families. Within-family dependence is unrestricted. Multiple co-primary contrasts use Holm's procedure @holm1979. For direction alone, the exact sign test on discordant families is far more economical. For example, 7 positive of 8 discordant families gives one-sided $p = 9\/256$.

_A hypothetical decision policy_, whose thresholds are placeholders to be fixed before data, adopts a policy–reader pair over the baseline ($pi_emptyset$) only if all of the following hold.

- (D1) The lower confidence bound on the equal-family exact-posting change is at least $delta_"min"$ per assigned field.
- (D2) The upper bound on the change in critical rate is at most $kappa_"max"$.
- (D3) The mean added cost is at most $c_"max"$ review units per document, and the measured 95th-percentile added latency is at most $ell_"max"$ seconds per page.
- (D4) The calibration check below passes.

_Falsifiers._

- (F1) On test families, if the observed exact-reading rate of a reader on conflict-selected crops falls below the calibrated kernel's value by more than the predeclared Hoeffding band, the kernel is refuted, and with it every risk guarantee derived from it (@thm-tv).
- (F2) The hypothesis that refinement helps is falsified if the reader contrast on pixel-identical crops is non-positive at its upper confidence bound, or if new critical postings increase.
- (F3) The hypothesis that adaptivity helps is falsified if $mu(pi_"ad", r) - mu(pi_"fix", r)$ at matched expected cost has an upper bound below $delta_"min"$.
- (F4) Any zero-likelihood event is counted and reported. A rate above the predeclared level refutes the hypothesis space.

= What earlier project records do and do not show <sec-evidence>

_A field that was already correct._ In an earlier stock observation of a synthetic development work order, the reader emitted the unit price `$28.50` exactly, with processed-score margins between $10.875$ and $15.375$ at its five predicted positions. A crop or re-read of that field could only preserve or damage it. It offers zero eligible recoveries. No crop, re-read or private evaluation was executed, so the number of measured extra passes is zero, and crop cost and physical re-read accuracy are unmeasured.

_Mapping is not reading._ A controlled three-family diagnosis of a structured-extraction pipeline found that variants with unfamiliar label wording scored $0\/23$ fields and $0\/43$ cells although all $66$ expected values were present in the reader's raw output. Elsewhere, a mapping change moved pooled field matches from $42\/92$ to $69\/92$ (27 gains, no losses), with equal-family means $0.50$ and $0.75$. These are extraction-and-mapping scores, not character-recognition accuracy. A crop policy improves _reading_. It cannot repair a field the mapping fails to locate, so evaluations must hold the mapping fixed or score reading separately.

_Runtime provenance only._ Recent CPU-only work established limited provenance of the runtime and recorded a literal mismatch in one environment value. It contains no recognition output and no observation of efficacy, latency or quality.

_What remains unmeasured._ Calibrated kernels for any real reader, the prevalence of printed mistakes and misbindings, crop costs and latencies, and the accuracy of any refinement are all unmeasured. Every number in @sec-worked is constructed.

= The smallest discriminating experiment <sec-smallest>

The first question is whether a better reader exists on identical pixels and whether its kernel can be calibrated. Without both, acquisition policies have nothing reliable to optimise. The smallest experiment that discriminates is therefore a reader comparison on pixel-identical crops with a built-in calibration check. The adaptive policy is the second stage, justified only by a positive first stage.

_Stage 1._

- _Sample._ Declare $frak(F)$ and sample $m$ fresh families never exposed to any author. Assign calibration and test roles by a predeclared random rule. In each test family take one document and its assigned fields.
- _Crops._ Apply $pi_"fix"$: every cell in a violated relation, plus one randomly chosen control cell per document. Produce each crop once and record its hash.
- _Readers._ The frozen $r_S$ and the frozen $r_A$ read the identical bytes.
- _Outcomes._ Record exact readings per crop and reader; postings under the frozen kernels, prior and losses; transitions; new critical postings; and the cost in reader calls and refinement iterations.
- _Calibration check._ Compare observed reading accuracy on conflict-selected and control crops with the calibrated kernels (F1). Count zero-likelihood events (F4).
- _Decision._ Apply the sign test on discordant families for the reader contrast at level $0.05$ and report its Hoeffding interval. Stop if (F1) or (F2) fires.

_Stage 2 (only if Stage 1 passes)._ On new test families, run $pi_"ad"$ free-running with each reader against $pi_"fix"$ at matched expected cost and against $pi_emptyset$, including untriggered documents in the denominator.

_Readings of the outcome._ A failed calibration check means the posterior guarantees do not apply. Report reading accuracy only and recalibrate on new families. No discordant families means refinement changes nothing on this population. Regressions at least as numerous as recoveries falsify the refinement hypothesis on identical crops. A significant excess of recoveries without new critical postings justifies Stage 2; it does not justify deployment.

#v(1em)
#block[
  #set text(size: 9.5pt)
  #strong[Closing note on provenance.] This draft was written by the eLedgerCare research role eld-owner-probe (Claude Opus 5.5) on branch `research/wp-0048-papers`, starting from repository revision `b592da6f`. The project records consulted were read-only: the coordinator verification of the controlled structured-coverage diagnosis (2026-11-17), the one-field feasibility research and verification (2026-11-26), the stock-observer verification (2026-11-27) and the runtime-provenance disposition (2026-12-03). All constructed numbers are reproduced by `finite-checks.py` (Python standard library only). No model, OCR engine, accelerator or document was executed for this paper, and none of its examples is a measurement. An earlier internal edition treated related mechanisms; it is an antecedent only, and no argument here depends on it. Scientific acceptance and any authorisation to run the proposed experiment belong to separate roles and evidence.
]

#bibliography("refs.bib", title: [References], style: "ieee")
