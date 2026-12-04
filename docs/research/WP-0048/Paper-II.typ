#import "style.typ": *

#show: paper.with(
  title: [Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops],
  byline: [Original manuscript by Claude Opus 5.5. Revised with the eLedgerCare coordinator (Codex).],
  pdf-author: "Claude Opus 5.5 and the eLedgerCare coordinator (Codex)",
  short: [Paper II · Costed evidence acquisition],
  date: [Revised edition · December 2026],
  keywords: ("value of information", "Bayesian sequential decisions", "abstention", "observation kernels", "Blackwell comparison", "Pinsker inequality", "document reading"),
  abstract: [
    When a document reader's output violates an arithmetic relation, for example line items that do not sum to a printed total, the conflict says that _something_ is wrong but not _what_. The cause may be a misread item, a misread total, a value bound to the wrong row or column, a value outside any enumerated candidate set, or an authentic arithmetic mistake printed on the page, which a ledger must record as printed. We formalise this as a finite decision problem over structured hypotheses about _printed_ values and show that an arithmetic constraint can direct the acquisition of new evidence but cannot license silent correction. Information is modelled as a filtration. The archive holds the page image, but the selector knows only what readers have reported, so deterministic reprocessing of pixels already conditioned on adds nothing, while revealing a crop reading to the selector can supply information discarded by the page summary. Two readers of identical pixels can still differ in computational accuracy. We give the posterior update with explicit treatment of zero likelihood, a Bayes posting rule with abstention as the safe default, a finite-budget Bellman recursion with history-dependent kernels and costs, and a risk bound for misspecified kernels: the terminal posting regret along a common acquisition policy is at most twice the maximum loss range times the total variation between posteriors, and its expectation is at most the loss range times $sqrt(2 "KL")$ by a conditional Pinsker argument. A fully worked invoice with a printed total of 58 shows equal-priced crops of very different value, a non-myopic optimal policy, the difference between same-source and independent re-readings, a confident wrong posting under a miscalibrated kernel, and the posting of an authentic printed mistake. We specify how a strong supervised one-shot crop reader and an optional post-trained anchored refinement should be compared on pixel-identical crops, separately from the crop-selection policy and from free-running adaptive evaluation, with family-level uncertainty and explicit costs. No measured benefit is claimed; the smallest discriminating experiment is stated.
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
    [@thm-tv], [Terminal regret is at most twice the loss range times total variation; a conditional KL bound follows], status("proved"),
    [@thm-contract], [Anchored refinement stabilises its _own_ decision under contraction; truth needs a separate premise], status("proved"),
    [@sec-worked], [The 58-total invoice: equal-priced crops, non-myopia, authentic mistakes, zero likelihood], status("worked"),
    [@sec-design], [A policy or a reader improves exact postings on a target population], status("hypothesis"),
  ),
  caption: [Principal claims and their status.],
) <tab-claims>

== Related work

Bayesian sequential decision-making with costly observations goes back to Wald's sequential analysis @wald1947 and Bellman's dynamic programming @bellman1957; DeGroot @degroot1970 gives the finite-horizon theory we use. The value of information was formalised by Howard @howard1966, and Chaloner and Verdinelli review Bayesian experimental design @chaloner1995. Blackwell's theorem @blackwell1953 characterises when one experiment is more informative than another for every decision problem; we use it to explain why a crop reading can add information relative to the selector's knowledge while never exceeding the information in the pixels. Chow @chow1970 derived the optimal error–reject trade-off that underlies our posting rule. Calibration of neural classifiers is studied by Guo et al. @guo2017. Pinsker's inequality and the chain rule for relative entropy are standard @cover2006 @tsybakov2009. TrOCR @li2023trocr is the model for the supervised one-shot reader. Iterating a learned map at test time has been studied in purpose-trained recurrent-depth language models @geiping2025recurrent. Our anchored refinement is instead a post-trained reader iterating on fixed crop pixels, and none of their results transfers to it without a test. Confidence intervals use Hoeffding’s inequality @hoeffding1963 with a simultaneous-error allocation; Holm’s procedure @holm1979 applies to the prespecified family of null tests.

= Printed values and structured hypotheses <sec-hyp>

== Records and printed values

#definition(title: [Record, printed value and relation])[
  A document region in scope has a finite set $J$ of _cells_. Each cell $j$ has a _printed value_ $v_j$, the string physically printed there as established by adjudication after a predeclared normalisation. A _relation_ is a predicate on printed values that documents usually satisfy, for example equality of the total and the sum of the parsed integer amounts in a common smallest currency unit for line items and a total. A document whose printed values violate a relation contains an _authentic printed inconsistency_ (called a printed mistake when the relation is known to apply). Its printed values remain the labels.
] <def-record>

== Structured hypotheses

#definition(title: [Structured hypothesis set])[
  Given an initial reading $R_0 = (r_j)_(j in J)$, a _structured hypothesis_ $h$ specifies (i) a printed value $v_j (h)$ for every cell, or the symbol $bot$ for "outside the enumerated support", and (ii) a _mechanism_ explaining $R_0$ that determines the observation kernels of @sec-kernels. Mechanisms are a reading error in one cell drawn from a confusion set, an authentic printed mistake (every cell read correctly), a row or column misbinding (a correctly read value assigned to the wrong cell), and an out-of-support catch-all. The set $cal(H)$ is finite, and a prior $pi_0$ on $cal(H)$ is calibrated on families reserved for calibration (@sec-roles).
] <def-hyp>

Keep three alphabet elements distinct. A verified blank is an authentic state with a declared, possibly postable “blank” decision. An unenumerated printed string has class $bot$ and is never posted as a literal. A missing observation is a reader return, e.g. no legible crop; it has its own likelihood under each hypothesis and remains in the denominator. An unscheduled or unavailable crop produces no return at all. Mechanisms may matter even when two hypotheses agree on values. A column misbinding and a glyph confusion that predict the same printed value can predict different readings of a fresh crop: a clean printed glyph re-reads reliably, a degraded one does not.

== Arithmetic proposes; it does not correct

#proposition(title: [No silent correction])[
  Let $r$ be an initial reading that violates a relation, and let $cal(H)_"auth" subset cal(H)$ be the hypotheses under which the printed values equal $r$ (authentic printed mistakes). Any rule that, on the event $R_0 = r$, posts a record $r' != r$ without further evidence posts at least one wrong field with conditional probability at least $pi(cal(H)_"auth" | R_0 = r)$. Every rule that posts a record satisfying the relation does so.
] <prop-nocorrect>

#proof[
  Under any $h in cal(H)_"auth"$ the printed record is $r$, and $r' != r$ differs from it in at least one cell, which is therefore posted wrong. The rule's output on $R_0 = r$ does not depend on $h$, so the probability of a wrong field is at least the conditional probability of $cal(H)_"auth"$. A record satisfying the relation differs from $r$, which violates it.
]

The rule is not merely risky at the margin. In the worked invoice of @sec-worked the most probable single-cell correction is still wrong with probability $7\/10$ (@ex-silent). A constraint, together with a model for authentic violations and reading errors, can change which hypotheses are plausible. It enters as prior mass and as a guide to which cell to examine, never as an observation of a printed value.

= Information: the archive, the selector and what is new <sec-info>

== The selector's filtration

Let $(Omega, cal(F), bb(P))$ carry the hypothesis $H$, the page pixels $X$ (held in the archive) and all acquisition, stopping and reader randomness. In the image-only experiment a master random seed is independent of $(H,X)$; a seed used internally for randomized routing is revealed to that policy when needed. There is no access to adjudication at decision time. All losses below are bounded functions of the chosen decision and the printed state. The initial page reading is $R_0 = rho(X)$. An _acquisition_ $a$ produces an observation $O = r_a (Gamma_a (X), xi)$, where $Gamma_a$ is a crop operator (box, registration and resampling) and $r_a$ a reader with internal randomness $xi$, if any. The selector's information after $t$ acquisitions is
$ cal(G)_0 = sigma(R_0), quad cal(G)_t = sigma(R_0, A_1, O_1, dots, A_t, O_t), $ <eq-filtration>
with $A_t$ measurable with respect to the preceding history and, for a randomized rule, its available coins. The archive contains $X$; in general it is not $cal(G)_t$-measurable: the selector knows only what readers have reported.

#proposition(title: [What reprocessing can and cannot add])[
  (a) If $sigma(O) subset.eq cal(G)$, then $bb(P)(H in dot | cal(G) or sigma(O)) = bb(P)(H in dot | cal(G))$ almost surely, the conditional mutual information $I(H; O | cal(G))$ is zero, and the Bayes risk of every decision problem is unchanged. In particular, re-running the deterministic page reader on the same pixels returns $R_0$ and adds nothing.
  (b) If $sigma(O) ⊈ cal(G)$, then $I(H; O | cal(G))$ may be positive even though $O$ is a deterministic function of the archived $X$.
  (c) Every crop reading, and every finite collection of them together with $R_0$, is a garbling of $X$ in Blackwell's sense. No acquisition policy that reads only crops of $X$ can achieve lower Bayes risk than a decision-maker who observes $X$ itself.
] <prop-zero>

#proof[
  (a) $cal(G) or sigma(O) = cal(G)$, so the conditional laws coincide. Mutual information is the expected divergence between them and is zero, and every Bayes rule is measurable with respect to the same $sigma$-algebra. (b) An example suffices. Let $H in {16, 18}$ with prior $(1\/2, 1\/2)$, let $X$ determine $H$, let $rho(X) = 16$ always (a downsampling page reader that cannot distinguish the glyphs), and let $r(Gamma(X)) = H$ (a full-resolution crop reader). Then $I(H; R_0) = 0$ and $I(H; O | R_0) = ln 2$ nats. (c) Fix a budget $b$ and pad each stopped history with a common absorbing symbol through step $b$. Conditional on $X$, $R_0$ is determined. If the history through step $t$ is computable from $X$ and the independent seed, so are stopping, the next box, the reader output and the next history. Induction gives a simulator of the complete stopped history under every hypothesis with the same conditional distribution given $X$. Applying its terminal decision is therefore an available randomized decision for an observer of $X$. Taking infima proves the risk order; nonnegative acquisition costs only increase the crop policy’s total cost when direct observation of $X$ is free. This is the direction of Blackwell’s comparison @blackwell1953. External information correlated with $H$ beyond $X$ would invalidate the simulator.
]

Part (c) bounds what crops can achieve. Part (b) explains why they can achieve anything: $R_0$ and a crop reading are both garblings of $X$, and neither need be a garbling of the other.

== Same-source repetition versus independent sources

A stochastic reader applied twice to the same crop produces $O_i = r(Z, xi_i)$ with $Z = Gamma(X)$ and independent $xi_1, xi_2$. The readings are conditionally independent given $(H, Z)$ but generally _not_ given $H$, because the pixels carry nuisance (blur, a smudge, a fold) beyond the printed value:
$ bb(P)(O_1 = o_1, O_2 = o_2 | h) = sum_z bb(P)(Z = z | h) bb(P)(o_1 | z) bb(P)(o_2 | z) != bb(P)(o_1 | h) bb(P)(o_2 | h). $ <eq-samesource>
For agreeing readings the inequality has a definite sign: $bb(P)(o, o | h) = bb(E)[bb(P)(o | Z)^2 | h] >= (bb(E)[bb(P)(o | Z) | h])^2 = bb(P)(o | h)^2$ by Jensen's inequality. Treating repeated readings as independent therefore understates the probability of repeated agreement, and it does so most for hypotheses under which the reading probability varies most with the pixel state. Relative to a hypothesis whose pixels are clean, this inflates confidence against the hypotheses whose pixels may be degraded. A deterministic reader re-run on the same bytes gives $O_2 = O_1$, the extreme case covered by @prop-zero(a). Readings of _different_ printings of the same value (a line amount and its copy on a remittance stub) can be conditionally independent given $H$. With complete history one may integrate out the latent pixel state at each step. Alternatively, augment the hypothesis with that state to restore conditional independence given the augmented state; @sec-samesource works an example.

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
Among equally probable postable values use a fixed total order on printed strings. When the set of postable candidates is empty, abstain, with the maximum postable mass defined as zero. A wrong posting enters the ledger silently and is _critical_; $L_W$ prices it in review units. Acquisition $a$ costs $c(a | eta) >= 0$ review units, possibly depending on history (the first crop of a page may pay for loading and registration). Abstention is the safe default, and ties go to it.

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
Let $cal(A)(eta)$ be the finite set of legally available acquisitions, allowing previous actions to affect availability. Put $min emptyset = +infinity$. Let $u_(a,o)=(pi^(a,o), eta dot (a,o))$ be the updated state. For $b>=1$ define
  $ Q_b (a;pi,eta) = c(a | eta) + sum_(o: Z(o)>0) Z(o) V_(b-1)(u_(a,o)). $ <eq-qcost>
  With $V_0 (pi,eta)=S(pi)$ the recursion is
  $ V_b (pi,eta)=min{ S(pi), min_(a in cal(A)(eta)) Q_b (a;pi,eta) }, $ <eq-bellman>

  where $Z(o) = sum_h pi(h) kappa_a (o | h, eta)$ and $pi^(a,o)$ is given by @eq-bayes. With finite $cal(H)$, finite observation sets and finitely many acquisitions, $V_b (pi_0, emptyset)$ equals the minimum expected total loss over all policies with at most $b$ acquisitions, and the minimising choices in @eq-bellman define an optimal policy.
] <thm-bellman>

#proof[
  Backward induction on $b$. For $b = 0$ the only policy stops, and its value is $S(pi)$ by @prop-post. Assume the claim for $b - 1$ at every reachable $(pi, eta)$. A policy with budget $b$ either stops, with value $S(pi)$, or acquires some $a in cal(A)(eta)$. Then, conditional on each $o$ with $Z(o) > 0$, it continues as a policy with budget $b - 1$ from $(pi^(a,o), eta dot (a,o))$, whose value is at least $V_(b-1)$ by hypothesis and attains it by the hypothesised optimal continuation. Observations with $Z(o) = 0$ have probability zero under the model and do not contribute (@prop-zl governs them if they occur). Taking expectations over $o$ and minimising over the finitely many alternatives gives @eq-bellman and its optimality. History dependence of $kappa$ and $c$ is carried by $eta$ in the state. For a deterministic implementation break value ties in favor of stopping, then by a fixed order of feasible queries.
]

The recursion makes three common shortcuts visible. The _myopic_ rule acquires the $a$ minimising the one-step look-ahead $c(a) + bb(E)[S(pi^(a,O))]$ whenever this is below $S(pi)$. It is optimal for $b = 1$ and not in general (@ex-bellman). Comparing acquisitions by how they _partition_ the hypotheses ignores probabilities, kernels and losses (@ex-buckets). The full history suffices for a known history-dependent kernel; augmenting the latent state is an alternative way to compute that kernel.

= The 58-total invoice, worked in full <sec-worked>

Every number in this section is reproduced exactly by `finite-checks.py`. The prior is conditional on the reported initial conflict. Throughout the exact and noisy budget tables each of the four registered cells is available at most once: $cal(A)(eta)$ removes a cell after it has been purchased. Distinct cells’ read errors are conditionally independent given $H$ in these tables. The subsequent same-source example explicitly changes that observation model. The prior, kernels and losses are constructed for illustration; in a study they would be calibrated (@sec-roles).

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

Assume an independently registered amount-column box reaches the authentic amount, including under misbinding; conditional on the targeted printed value the error law in this example is deliberately shared across mechanisms. Now let each crop return the printed value with probability $q = 9\/10$ and its confusion partner with probability $1\/10$. Under $H_bot$ a crop of $i_2$ returns "other" with probability $9\/10$ and 23 or 25 with probability $1\/20$ each.

#example(title: [Equal partitions, unequal values])[
  The crops of $i_1$ and of $i_3$ induce the same partition _sizes_: each separates one hypothesis ($H_1$, respectively $H_5$) from the other five. The $i_1$ crop isolates more prior mass ($3\/10$ against $1\/10$). Yet its one-step value is $39\/10$, against $87\/25 = 3.48$ for $i_3$. The $i_3$ crop is better because $i_3$ is already nearly settled: reading 17 (probability $41\/50$) lifts $pi(i_3 = 17)$ to $81\/82 > 19\/20$, so the field can be posted. Reading $i_1 = 16$ (probability $33\/50$) lifts $pi(i_1 = 16)$ only to $21\/22$. That posts $i_1$, at a residual risk of $10\/11$, and nothing else. Reading $i_1 = 18$ instead makes $H_1$ dominant ($27\/34$), and because $H_1$ explains the conflict, $pi(i_3 = 17)$ rises to $33\/34$ and _that_ field becomes postable. Partition sizes, and even partition masses, do not determine value. The kernel, the loss thresholds and the dependence of one field's posterior on another's evidence all matter. The remaining one-step values are $183\/50$ for $i_2$ and $19\/5$ for T.
] <ex-buckets>

An equal-priced but uninformative acquisition, re-running the page reader on the same pixels, has value $S(pi_0) + c = 41\/10$ by @prop-zero(a). It is strictly worse than stopping.

#example(title: [The optimal policy is not myopic])[
  With budget $1$ the best acquisition is $i_3$, with value $87\/25 = 3.48$. With budget $2$ the optimal _first_ acquisition is $i_2$, with value $1609\/500 = 3.218$. If $i_2$ reads 23 (probability $279\/400$) it next crops $i_3$; if 25 (probability $103\/400$) it crops T; if "other" (probability $9\/200$) it stops, having detected the out-of-support hypothesis. The greedy policy that applies the one-step rule twice has value $1619\/500 = 3.238$. With budget $3$ the optimum is $57533\/20000 approx 2.8767$, again starting with $i_2$. The crop of $i_2$ is not the best single crop, but its three-way outcome is the best guide for the next one.
] <ex-bellman>

_Two changes of premise._ If revisiting the same cell is permitted and supplies a fresh independent draw conditional on $H$, the action set and kernel both change. At budget two, querying $i_1$ first and then optimally continuing gives the minimum $59\/20$ rather than $1609\/500$; at budget three the minimum is $387131\/160000$ and starts with $i_2$. This assumption cannot be obtained by repeatedly decoding a deterministic image. A second failure concerns geometry. Suppose the putative $i_3$ crop under $H_5$ returns to the quantity box, which says 17, giving “17” probability $9\/10$, the same as under each non-$H_5$ hypothesis. The reading leaves the true posterior mass on amount 17 at $9\/10$. The value-only model reports $81\/82$ and posts 17. Given this reading its true loss is $20(1\/10)=2$ versus one for abstention. The unconditional probability of this particular wrong post is $(1\/10)(9\/10)=9\/100$. This is why box-to-row and box-to-column evidence must be independently checkable.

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

#theorem(title: [Terminal decision risk under a common acquisition policy])[
  Fix a history $g$ with positive probability under laws $P$ and $Q$. On one finite state space let $p_g=P(H in dot | G=g)$ and $q_g=Q(H in dot | G=g)$. For a terminal decision $d$ set $B_d=max_h ell(d,h)-min_h ell(d,h)$ and $B=max_d B_d$. Write $r_p (d)=sum_h p_g (h) ell(d,h)$, with $r_q$ analogous, and let $d_p,d_q$ minimize their respective risks. Then
  $ r_p (d_q)-r_p (d_p) <= (B_(d_q)+B_(d_p)) "TV"(p_g,q_g) <= 2 B "TV"(p_g,q_g). $ <eq-risk>
  Under a common policy, if $P_(H,G) << Q_(H,G)$, the $P$-expected terminal regret is at most $B sqrt(2 "KL"(P_(H,G) || Q_(H,G)))$. One may use $B=L_W$ for a single post and $B=abs(J)L_W$ as an upper bound for joint loss over the assigned record.
] <thm-tv>

#proof[
  Subtract from each loss the midpoint of its range in $h$. The absolute expectation difference is then at most $B_d sum_h abs(p_g (h)-q_g (h))/2=B_d "TV"(p_g,q_g)$. Insert $r_q (d_q)$ and $r_q (d_p)$ between the two true risks; $r_q (d_q)-r_q (d_p)<=0$. Bounding the remaining terms proves @eq-risk. Pinsker’s inequality bounds each posterior TV by $sqrt("KL"(p_g || q_g)/2)$ @cover2006. Apply Jensen’s inequality and the chain rule
  $ "KL"(P_(H,G)||Q_(H,G)) = "KL"(P_G||Q_G) + bb(E)_P "KL"(p_G||q_G), $ <eq-chain>
  where capital $P_G,Q_G$ denote _marginal history laws_, and lower-case $p_G,q_G$ are random posteriors. The first term is nonnegative.
]

For a randomized common policy with horizon $b$, include $R_0$ in $G$ and pad after stopping at $tau$ with deterministic dummy actions and observations. Factor each joint path probability into the initial law of $(H,R_0)$, action kernels and conditional reading kernels. In the log likelihood ratio the common action and padding probabilities cancel on $P$-reachable paths. Taking expectation gives the initial joint KL plus
$ sum_(t=1)^b bb(E)_P [ bb(1)[tau >= t] "KL"(kappa^P_(A_t)(dot|H,eta_(t-1)) || kappa^Q_(A_t)(dot|H,eta_(t-1))) ]. $
The initial term is zero if the initial joint laws agree, including when conditioning both models on the same $R_0$ and same initial posterior. A shared marginal prior for $H$ alone does not suffice. At a history impossible under $Q$ its posterior is undefined; @prop-zl governs. If the history is possible but some hidden truths are outside model support, embed the two posteriors on their union; the TV inequality still holds while the KL bound can be infinite.

_A two-policy bound._ Let $L_P^u$ be the joint law of the hidden state and complete padded transcript under a fixed policy $u$ in environment $P$. Include its terminal action in that transcript. Acquisition charges and terminal losses must be the same functions of the transcript and hidden state under both environments. For $b$ queries with cost at most $c_max$ each, total trajectory loss lies in $[0,C]$, $C=b c_max+abs(J)L_W$. Let $u_P,u_Q$ minimize their respective total expected losses $J_P,J_Q$ over the same finite class. Then
$ J_P (u_Q)-J_P (u_P) <= C (d(u_Q)+d(u_P)). $
Here $d(u)="TV"(L_P^u,L_Q^u)$ compares the environment laws under one common policy. Indeed insert $J_Q (u_Q)$ and $J_Q (u_P)$, drop the nonpositive middle difference, and bound each expectation change by $C$ times its path-law TV as in @eq-risk. A uniform bound over policies suffices but may be unavailable. This result needs the unchosen path law as well.

_The cost of choosing the wrong experiment._ Terminal regret along a common path does not bound regret for choosing a different path. On the invoice, let the true acquisition be exact and the model believe every acquisition is an uninformative coin or constant, independent of $H$. With a positive query cost the model strictly prefers to stop for every budget. If the initial priors agree, its observed history has zero joint KL. For $b=1$ true optimal loss is $11\/5$, versus 4 for stopping: sequential regret $9\/5$. For $b=2,3$ the regrets are respectively $293\/100$ and $707\/200$. A guarantee for choosing a policy would need evidence on policies or actions that were never taken under the stopping model.

#example(title: [A confident wrong posting from a miscalibrated kernel])[
  Take field $i_2$ with prior $(23, 25, bot) = (3\/4, 1\/5, 1\/20)$. The model $Q$ says a crop reads the printed value with probability $9\/10$; the truth $P$, on an unseen typeface, is $3\/5$, with the same confusion structure. After reading "23" the model posterior is $(30\/31, 8\/279, 1\/279)$, so $Q$ posts 23. The true posterior is $(5\/6, 4\/27, 1\/54)$, under which abstaining is optimal. The regret is $20 dot (1\/6) - 1 = 7\/3$ review units. Here $"TV" = 25\/186 approx 0.1344$, the refined bound $(20 + 0) "TV" = 250\/93 approx 2.688$ is nearly tight, and the crude bound $2 B "TV" approx 5.376$ is loose. Pinsker holds with $sqrt("KL"\/2) approx 0.2730$. Averaged over readings, the expected regret is $63\/50 = 1.26$. The expected total variation is $16167\/63860 approx 0.2532$, so $2B dot bb(E)["TV"] approx 10.13$. The joint divergence is $"KL" approx 0.3112$ nats, giving $B sqrt(2 "KL") approx 15.78$. The bounds hold, and the Pinsker route is loose by an order of magnitude on this example.
] <ex-tv>

_Out of support._ If the truth places mass where the model places none, for example a printed $i_2 = 28$ under a model without $H_bot$, then the joint KL divergence can be infinite and the KL bound vacuous. The TV estimate applies at common positive-probability histories on the union support, but may give only the trivial loss-range control. At a model-impossible history abstain and count the failure. The dangerous version is a _constrained_ reader whose output alphabet is limited to the enumerated candidates ${23, 25}$: it must map a printed 28 to one of them, the zero-likelihood alarm of @prop-zl can never fire, and the posterior can concentrate on a wrong value.

#example(title: [A support failure without an alarm])[
  Drop $H_bot$ and renormalise, so the model's prior for $i_2$ is $(23, 25) = (15\/19, 4\/19)$. Let the printed value be 28, and let a constrained crop reader return 23. With the $9\/10$ kernel, the model posterior is $pi(23) = (15\/19 dot 9\/10) \/ (15\/19 dot 9\/10 + 4\/19 dot 1\/10) = 135\/139 > 19\/20$, so the system posts 23, a critical wrong posting with no alarm. With $H_bot$ in the model and an unconstrained reader that returns "other", the posterior of $H_bot$ becomes $1$ and the field is withheld, because $bot$ is not postable.
] <ex-support> Readers should therefore be able to emit out-of-support strings, $cal(H)$ should contain an explicit catch-all with its own kernel, and calibration should be checked against adjudicated samples, because no internal statistic can detect a support error that the reader's alphabet hides.

= Readers on pixel-identical crops <sec-readers>

== The crop and the one-shot reader

#definition(title: [Registered crop and pixel identity])[
  A _crop operator_ $Gamma (X; b, phi)$ maps the page image, a box $b$ and registration parameters $phi$ (offset, scale, deskew, resampling filter, output size) to a byte array $z$. Two readers are compared on _pixel-identical_ crops when both receive the same $z$, verified by a cryptographic hash, produced by one invocation of $Gamma$.
] <def-crop>

_Conventional supervised baseline._ Let a registered RGB crop be $z in {0,dots,255}^(h_c times w_c times 3)$, with declared height and width in pixels. The tokenizer has $V$ symbols including an end marker. Label sequence $y_(1:T)$ ends at that marker. Write $E_theta (z) in RR^(m times d)$ for the visual features, and let the one-pass decoder return logits in $RR^V$ from the features and prefix. Gold prefixes are available only in training; at test time decode using emitted prefixes, a frozen tie order, terminal marker and length cap. Missing delimiters, timeouts and unreachable outputs receive declared failure status. A fixed program validates the cell identity and converts the reading to a posting or abstention.

Use a common finite-dimensional parameter vector $theta in RR^p$ for both readers. One consequential design choice is to reuse a learned visual block with the _same weights_, so that an ordinary pass trains those weights. Concretely let $s_0=F_theta (E_theta (z)) in RR^(m times d)$ be the one-pass state; one extra evaluation of the tied final map uses both $s_0$ and a fixed feature array of the same crop to produce a new state in $RR^(m times d)$. The map and head must already be defined at the frozen starting checkpoint. A newly initialized adapter requires an explicitly labeled initialization arm and parameter-matched controls. For depth $k in {0,K}$ denote the token distribution from the resulting state by $p_(theta,k)$. Terminate at the predeclared $K>=1$ additional iterations, with $k=0$ the strongest eligible ordinary one-pass architecture of this common family.

For a cropped training example with target $y$, define the differentiable teacher-forced score in nats per token
$ L_k (theta;z,y)=-1/T sum_(t=1)^T ln p_(theta,k)(y_t | y_(<t),z). $ <eq-reader-loss>
Sample families uniformly, then a document and assigned crop by a declared rule inside each family. Conventional training minimizes the empirical family mean of $L_0$; depth-aware training minimizes the same family mean of $(1-omega)L_0+omega L_K$, with $0<omega<=1$ fixed in advance. Initialize both independently from the same stable weights $theta_b$; they can train in parallel. Freeze vocabulary, support, optimizer, parameter mask, data stream, augmentation and seed pairing. Use the same number of optimizer updates for a recipe comparison. Also compare under an equal total training-compute budget by giving the conventional method the corresponding extra updates, and disclose the resulting effective data passes. Select on disjoint validation families. These two budgets answer different questions. The discontinuous posting and abstention rule is evaluated after fitting. It is never differentiated.

_Checkpoint selection._ Freeze a finite candidate grid and fixed-dose crop schedule before opening the reader-validation families. For each saved checkpoint of either training recipe, compute its equal-family validation exact-string rates at $k=0$ and $k=K$ without a post-processing solver. Select the highest arithmetic mean of the two rates within each recipe, breaking ties by the earliest training step and then a fixed candidate order. The same selector in both recipes defines the checkpoints for @eq-train-interaction. Separately select each deployment recipe at its intended inference depth; the strongest deployable conventional one-shot is chosen solely by one-pass validation performance. Report this pairing in addition to the symmetric factorial and explicitly label its selection-procedure effect. Training executes only the recipe's declared forward graph; symmetric validation may use both depths. Policy choices use separate families.

Conditional on the trained candidate grid, each of the $M_v$ preregistered scores actually compared is a mean of $m_v$ independent family scores in $[0,1]$. Assuming these families sample the validation target, Hoeffding and a union bound give simultaneous deviations at most $sqrt(ln(2 M_v \/ alpha) \/ (2 m_v))$ with probability at least $1-alpha$. This bounds the optimism of a selected score relative to its own population value; ranking regret against the best true grid candidate can be twice that bound. No independence across candidate scores is needed.

The strong one-shot challenge $r_S^+$ is selected within a predeclared set using only reader-validation families. It includes a conventional wider single pass within the proposed inference-cost envelope, or a parallel independent one-shot ensemble at matched measured cost if that is the feasible comparator. Record which resource is matched, including parameter count, as well as training FLOPs, memory and runtime. An ensemble is a separately named high-compute comparator. It cannot stand in for the common-parameter factorial. At fixed complete $z$, a Bayes rule permitted unlimited computation sees all the crop evidence. Refinement can improve a restricted decoder’s approximation to that rule; it cannot add pixel information. A policy-level advantage must therefore survive comparison with this stronger one-shot challenge.

== Anchored, state-retaining refinement

The optional treatment is a reader $r_A$ that iterates on the same crop. With state $s_k$ in a metric space $(cal(S), d)$,
$ s_0 = "init"(z), quad s_(k+1) = Phi_theta (s_k, z), quad k = 0, dots, K - 1, $ <eq-refine>
where $"init"(z)$ is, for example, the one-shot reader's internal state, and the decision is $D(s_K)$, a value or abstention. The iteration is _anchored_ because the pixels $z$ re-enter at every step, and _state-retaining_ because $s_k$ is carried forward rather than recomputed. The depth-aware recipe unrolls this map and applies @eq-reader-loss to the differentiable output distribution; $D$ denotes the subsequently frozen discrete decision. The one-shot and depth-aware training branches start independently from $theta_b$.

#theorem(title: [Conditional decision stability])[
  Suppose $Phi(dot, z)$ is an $alpha$-contraction on the nonempty complete space $(cal(S), d)$ with $0 <= alpha < 1$, with fixed point $s^*(z)$. Suppose $D$ is constant on the open ball of radius $r(z) > 0$ around $s^*(z)$. Then $D(s_k) = D(s^*(z))$ for all $k >= k_0 = min{k in NN_0 : alpha^k d(s_0, s^*) < r}$. Here $0^0 := 1$. The limit decision agrees with truth only under an additional correctness premise.
] <thm-contract>

#proof[
  Banach's fixed-point theorem gives a unique $s^*$ and $d(s_k, s^*) <= alpha^k d(s_0, s^*)$. For $k >= k_0$ this is below $r$, so $s_k$ lies in the ball where $D$ is constant. The assumptions mention only $Phi$, $D$ and $z$, never the printed value.
]

Without a contraction, the only unconditional properties are finite invariants: the anchor $z$ is fixed, the budget $K$ is fixed, and the output is a deterministic function of $(z, s_0, K)$ for a deterministic $Phi$. Correctness requires a separate, empirically validated premise about where $s^*$ lies. The scalar model $s_(k+1) = beta s_k + (1 - beta) t(z)$ with posting gate $gamma = 1\/2$ ($+$ if $s >= gamma$, $-$ if $s <= -gamma$, else abstain) shows the possibilities. Here "$+$" is the printed value.

#figure(
  booktab(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: (left, center, center, center, center, center, center),
    header: ([Case], [$(s_0, t, beta)$], [$k = 0$], [$k = 1$], [$k = 2$], [$k = 3$], [$k = 4$]),
    [Recovery], [$(-1\/2, 1, 1\/2)$], [$-1\/2$ ($-$)], [$1\/4$ (a)], [$5\/8$ ($+$)], [$13\/16$ ($+$)], [$29\/32$ ($+$)],
    [Sharpened], [$(3\/4, -1, 1\/2)$], [$3\/4$ ($+$)], [$-1\/8$ (a)], [$-9\/16$ ($-$)], [$-25\/32$ ($-$)], [$-57\/64$ ($-$)],
    [Boundary], [$(0, 1\/2, 1\/2)$], [$0$ (a)], [$1\/4$ (a)], [$3\/8$ (a)], [$7\/16$ (a)], [$15\/32$ (a)],
    [Oscillating], [$(1\/2, 0, -1)$], [$1\/2$ ($+$)], [$-1\/2$ ($-$)], [$1\/2$ ($+$)], [$-1\/2$ ($-$)], [$1\/2$ ($+$)],
  ),
  caption: [Anchored refinement in a scalar model: the state $s_k$ and, in parentheses, the decision ($+$ posts the printed value, $-$ posts the wrong value, a abstains). The fixed point is $t$, and $k_0 = 2$ in the first two rows. The iteration converges to its own answer, which is right in the first row and wrong in the second.],
) <tab-refine>

In the recovery row the one-shot state posts the wrong value, and two iterations post the printed value. In the sharpened row the one-shot reading is right and two iterations post a confident wrong value, a critical regression. In the boundary row the fixed point lies exactly on the gate, so the iteration approaches it from inside without ever crossing. With $beta = -1$ the decision depends on the parity of $K$. All $K$ iterations read the same pixels, so their outputs are one reading for the purposes of @eq-bayes, never $K$ independent readings.

= Experimental design <sec-design>

== Factors and identified contrasts

_Identical-pixel training and architecture factorial._ For one frozen crop schedule $u$, let $M_(g,k)(u)$ denote the mean correct-posted fraction for a randomly sampled family (the scored unit is an assigned printed field). Training factor $g in {b,s,a}$ denotes respectively the untouched starting weights, conventional supervised weights, and weights from the depth-aware objective. Evaluation factor $k in {0,K}$ denotes ordinary inference or feedback on the same pixels. All six cells use a common architecture, tokenizer, registration, gold-blind decoder and termination rules. Measure exact _strings_ before the solver as well as final posts. Hold the downstream solver code, loss, candidate construction and cell schedule fixed. For an inference-only diagnostic use one common predeclared mapping of strings to actions. For the deployable comparison additionally calibrate a separate observation kernel for each reader, state that this changes its posting model, and report both outcomes.
$ A_g=M_(g,K)-M_(g,0), quad I_"train"=A_a-A_s. $ <eq-train-interaction>
Here $u$ is suppressed on both sides. $A_b$ is the untrained architectural contrast, $A_s$ the repeat after ordinary fitting, $A_a$ the repeat after depth-aware fitting. $M_(s,0)-M_(b,0)$ is the gain from conventional training at fixed conventional inference. $I_"train"$ asks whether training for repeat changes its incremental value. If only the diagonal $M_(a,K)-M_(s,0)$ were observed these components could not be identified; an extra point of accuracy on that diagonal could arise entirely from either factor. $r_S^+$ challenges the best observed common-family configuration on identical bytes. Count calls, pixels, serial depth, peak memory and wall time, including shared encoding once and any cache reuse; $K$ does not determine latency. For a constructed cost ledger take 64 image patches of 16 by 16 RGB pixels, hidden width 512, four encoder layers of feed-forward width 2048, and 16 readout positions over a 96-symbol alphabet plus one terminal class. Count one multiply–accumulate as one unit, exclude bias, nonlinearities and memory traffic. The ledger assigns 847,249,408 multiply–accumulates to encoding, 33,554,432 to cached keys/values, 42,991,616 per tied visual pass and 794,624 to a readout. One versus four physical visual passes cost 924,590,080 versus 1,053,564,928 multiply–accumulates, a ratio of 1.1395. The example compares $k=0$ to $k=3$ additional passes. Neither ratio nor operation count is a measurement of time.

_Acquisition at a fixed price._ Independently register both amount and total boxes using visible row and column context. Freeze the initial transcript, geometry, budget and a target population before seeing test truth. Compare fixed schedule $u$ (one cell chosen by a predeclared conflict-based rule using only the initial report) to $v$ (one eligible cell drawn from a fixed-cost uniform schedule). Match the actual per-query acquisition price or stratify by measured price; match solver, reader and crop-count budgets. Both can differ from the no-acquisition baseline $n$. Crossing the two paid schedules with two frozen readers distinguishes the value of _where to look_ from the value of changing the reader on the same scheduled inputs. Outcomes for diagnostic control crops outside the schedules are recorded separately and are never fed into the decision. If no eligible cell exists, use the same declared fallback in both.

_Free-running policies._ Let $w$ select up to $b$ queries adaptively using @eq-bellman, $u$ be a fixed schedule, $r$ a frozen reader and $mu(w,r)$ its equal-family mean. Match budget ceilings and calibrate a comparison at matched expected spend on policy-validation families. Publish realized spending and the associated uncertainty separately. The genuine policy-by-reader interaction at those settings is
$ I_"policy"=&[mu(w,r_A)-mu(u,r_A)] \ &-[mu(w,r_S)-mu(u,r_S)]. $ <eq-policy-interaction>
Each adaptive arm follows its own observed history to a stop. Compare to $mu(n)$ for the total value of access; subtracting this common no-crop rate twice would return the reader difference alone. Off-policy decomposition is optional. If the route from reader $x$ is imposed on reader $y$, define $m_(y|x)$ only after specifying the registration, coupled noise, within-reader state updates, observability of $x$’s readings, and a separately calibrated _joint_ law conditional on the selection event. A marginal kernel for $y$ under a different policy is insufficient. When all four such worlds are defined, one decomposition of $m_(A|A)-m_(S|S)$ is $(m_(A|S)-m_(S|S))+(m_(A|A)-m_(A|S))$; adding and subtracting $m_(S|A)$ instead yields a second. Their allocations differ by the reader–route interaction. Without a supported hybrid record, report free-running cell means and leave the decomposition unidentified. Deterministic stateless replay on precomputed registered cells can be exact when acquisition has no history-dependent effects. New crops or registration, retained cross-crop state and stochastic acquisition otherwise require their actual specified joint process.

#figure(
 booktab(columns:(auto,1fr), align:(left,left), header:([Contrast],[Meaning and held conditions]),
 [Training × depth],[@eq-train-interaction on identical crop bytes; compare both training recipes at both inference depths.],
 [Acquisition],[$mu(u,r)-mu(v,r)$ at matched crop price, fixed reader.],
 [Access],[$mu(u,r)-mu(n)$ includes the cost and information of buying crops.],
 [Policy × reader],[@eq-policy-interaction; run all four cells under their own decision rules.]),
 caption:[Different comparisons answer different operational decisions.],
) <tab-contrasts>

== Roles of families <sec-roles>

Assign complete document families to independent roles before observing outcomes. Keep all pages, variants, augmentations and near-duplicates of a family together. Use independent adjudication of the literal printed value, authenticity and spatial binding, with disagreements resolved under a rule blind to both readers. Price review and critical errors from a declared decision context before tuning. Calibrate only frozen readers on crops sampled under the intended selection mechanism, including adequately supported history strata. A planned schedule for which those observations are unavailable remains unevaluable.

#figure(
 booktab(columns:(auto,1fr), align:(left,left), header:([Role],[Permitted use]),
 [Training],[Fit the two supervised recipes on identical families; fitting uses no other families.],
 [Reader validation],[Select one checkpoint per recipe, plus the strong one-shot challenge, before calibration.],
 [Calibration],[Fit priors and feasible reader- and selection-specific observation laws; reserve an independent calibration-audit sample for finite frequency comparisons.],
 [Policy validation],[Choose among prespecified budgets or gates under fixed losses and calibrations; freeze the complete policy and audit bins.],
 [Test],[Independently sampled untouched families. No reselection, calibration update or gate tuning.]),
 caption:[Family partitions, including separate reader and policy selection.],
) <tab-roles>

== Selected subsets cannot establish population efficacy

Draw a family uniformly from the target law, then one of its assigned fields uniformly; let $D$ be its paired change in correct-posted status. Let $T$ denote whether its document satisfies the prespecified trigger. By conditional expectation,
$ bb(E)D=bb(P)(T)bb(E)[D|T]+bb(P)(T^c)bb(E)[D|T^c]. $ <eq-trig>
For strictly gated policies that both retain the same page decisions on $T^c$, the last conditional mean is zero. With trigger prevalence $1\/5$ and conditional gain $3\/10$, this gives $3\/50$. If control crops are allowed to alter untriggered decisions, the term must be measured: an untriggered gain $1\/40$ instead gives $2\/25$. Prevalence must use that same sampling law. Selection-only diagnostic cases cannot establish population benefit. Compensating errors and fields with no arithmetic relation remain in the denominator.

= Estimands, uncertainty and decision policy <sec-inference>

For each assigned field and arm the outcome is a correct posting (C), a wrong posting (X, critical), an abstention (A) or a failure (Fl, for example a refutation by @prop-zl or a reader error). Exactness is $Y = bb(1)[O = "C"]$. Comparing a treatment with a control over all $N$ assigned fields, recoveries $R$ (control not exact, treatment exact) and regressions $G$ give the pooled exact-field change $(R - G)\/N$. Abstentions and failures remain in $N$, and the full transition table and the number of _new_ critical postings are reported alongside. Coverage is the posted fraction, and the critical rate is the wrong-posted fraction. Cost per document is reported in device-independent units (crops, reader calls, refinement iterations, pixels processed) and as wall-clock latency measured prospectively on declared hardware. No latency or quality observation is reported in this paper.

As a constructed reporting check, take eight assigned fields. Of four correct controls, three stay correct and one becomes wrong. Two wrong controls recover. Of two withheld controls, one recovers and one stays withheld. The exact gain is $(3-1)/8=1/4$; coverage rises from $6/8$ to $7/8$, and wrong postings decline from two to one, yet one _new_ critical error is introduced. Paired transition counts reveal all three facts. Report mean and upper-tail end-to-end time, actual acquisition cost, all uncompleted arms and the assigned-family denominator even when every reading is withheld.

Sample $m$ independent families from the declared population, each with at least one assigned field, holding the trained readers, calibration and decision rules fixed. Let $c_i$ be the coefficients of a prespecified contrast over arms, with $sum_i c_i=0$; write $Lambda=sum_i abs(c_i)$. For each family take its mean correct-post rate in every arm, multiply by the respective coefficients and sum to obtain $D_f$. Its range has width at most $Lambda$: the largest possible sum is the sum of positive coefficients and the smallest is the sum of negative coefficients. Dependence between arms and fields within a family is unrestricted. Hoeffding’s inequality across families therefore gives
$ overline(D) plus.minus Lambda sqrt(ln(2 \/ alpha) \/ (2 m)). $ <eq-cluster>
For a pairwise change $Lambda=2$. Its 95% half-width is 0.3507 for 60 families and 0.1358 for 400; a half-width at most 0.05 needs 2,952 families. An interaction in @eq-train-interaction or @eq-policy-interaction has four signed cells and $Lambda=4$. At 400 families its half-width is 0.2716, and a 0.05 half-width needs 11,805. To see the cost of using the wrong width, assign per-family interaction $+2$ or $-2$ with equal probability. At $m=400$, letting $B_c$ count the positive families gives $B_c tilde "Binomial"(400,1/2)$ and mean estimate $4 B_c/400-2$. The exact probability of excluding zero using the narrower 0.1358 interval is 0.1769. For the valid 0.2716 interval it is 0.0059.

With $J_c$ prespecified intervals use $alpha/J_c$ or another prefrozen simultaneous allocation. Holm’s step-down procedure instead tests predeclared null thresholds. For a pairwise comparison the field-pooled statistic $(sum_f n_f D_f) \/ (sum_f n_f)$ counts all assigned fields. If family sizes vary, conditional weights $w_f=n_f \/ (sum_g n_g)$ target the random quantity $sum_f w_f bb(E)[D_f|n_f]$ with two-sided half-width $sqrt(2 ln(2 \/ alpha) sum_f w_f^2)$. That target differs from the population ratio $bb(E)[n_f D_f] \/ bb(E)[n_f]$, whose inference requires additional assumptions on family sizes. For unequal magnitudes, a sign test does not test the equal-family mean.

_Rare harms and cost ceilings._ Let one family event indicate any newly introduced critical wrong posting; this Bernoulli event upper-bounds the family fraction newly posted wrong, hence also its signed critical-rate increase. For $m$ independent identically sampled families and zero events, solve $(1-p)^m=alpha$ to obtain the exact one-sided upper confidence limit $1-alpha^(1/m)$ @clopper1934. At 95% one-sided confidence, zero events in 2,995 families are needed to certify $p<=0.001$. Positive counts use the corresponding exact binomial inversion. For one arm’s cost, if each family’s mean acquisition charge lies in $[0,C_a]$ with $C_a=b c_max$, use width $C_a$ in the bounded-mean interval. Against a zero-cost baseline the same width applies to the increment. A difference between two paid arms can range from $-C_a$ to $C_a$ and requires width $2 C_a$ unless sharper paired limits are justified. Add declared caps for inference compute when it is priced. Unbounded latency has no such Hoeffding interval; report its prespecified workload statistic or use a separately justified tail design. Confidence levels for multiple claims must be jointly allocated.

_Calibration as a checkable claim._ Freeze a finite list of $J_s$ comparisons across cell type, confusion or mechanism, binding reliability, reader and reached decision-history class. A comparison can be the frequency of a particular reported symbol conditional on one adjudicated printed class, including out-of-support and failure outputs. Use independently adjudicated families in calibration and test, sampling at most one eligible observation per family per stratum by a fixed random rule, or predefined bounded family contributions with the same estimand in each split. Take unweighted means of these independent cluster quantities, which lie in $[0,1]$. Conditional on fixed positive sample counts $m_c,m_t$ under non-informative within-stratum sampling, independent draws from a common conditional law have
$ t_s=sqrt(1/2 ln(2 J_s/alpha) (1/m_c+1/m_t)). $ <eq-calibration-band>
Indeed the mean-difference terms have squared ranges summing to $1/m_c+1/m_t$; two-sided Hoeffding and a union bound give simultaneous coverage. Define calibration bins and schedules before the audit; a trained kernel may not be treated as a raw calibration frequency unless it has that construction. For a general learned model also assess its frozen predicted-minus-observed probabilities on independent audit families. Conditional on prespecified individual covariates and frozen predictions $p_j$, each binary residual $Y_j-p_j$ lies in $[-p_j,1-p_j]$, of width one. For independent audited units (one per family in a stratum), the conditional mean-residual half-width is $sqrt(ln(2 J_s \/ alpha) \/ (2 m_"audit"))$. This centers the deviation at the conditional means, so it tests conditional calibration for that covariate design. For an unconditional population mean with varying predictions, residuals can attain both $-1$ and $+1$ across families; use width two unless a common narrower bound is justified. Inspect both directions, all planned output classes and coverage. In unsupported strata report counts and withhold the corresponding claim. With cohorts mixed in proportions $3/4$ and $1/4$ and true accuracies $1$ and $3/5$, aggregate accuracy is exactly $9/10$, although a kernel claiming $9/10$ for either stratum is wrong for both. Passing a finite suite of checks cannot establish full history-conditional calibration.

_Predeclared decisions._ Let the customer declare a smallest worthwhile correct-post gain $delta_"min"$, largest tolerable critical-rate increase $kappa_"max"$, added cost ceiling and tail-latency ceiling before any test outcomes. Rank fixed-crop and adaptive comparisons separately. Require a simultaneous lower confidence bound above the gain threshold and upper bounds below the critical-risk and cost ceilings, together with satisfactory binding and supported calibration. Specify a tail-latency sampling design or treat its gate explicitly as a finite workload acceptance criterion. Correct comparisons for multiplicity. An upper gain bound below threshold rules out the prespecified useful effect at the declared confidence level. Crossing neither boundary leaves the comparison inconclusive. A verified zero-likelihood observation triggers withholding for that document and refutes exact model support there; report its frequency and uncertainty. A finite excess of new severe events can also trigger a prespecified operational stop independently of the population inference.

= What earlier project records do and do not show <sec-evidence>

_A field that was already correct._ In an earlier stock observation of a synthetic development work order, the reader emitted the unit price `$28.50` exactly, with processed-score margins between $10.875$ and $15.375$ at its five predicted positions. The five score comparisons are from the stock-observer record (WP-0043); the frozen joint launcher qualification returned mismatch, with 0/1 qualified pairs and 0/5 qualified capture rows. A crop or re-read of that already-correct field could only preserve or damage its correctness. It offers zero eligible recoveries. No crop, re-read or private evaluation was executed, so the number of measured extra passes is zero, and crop cost and physical re-read accuracy are unmeasured.

_Mapping is not reading._ A controlled three-family diagnosis of a structured-extraction pipeline found that variants with unfamiliar label wording scored $0\/23$ fields and $0\/43$ cells although all $66$ expected values were present in the reader's raw output. In the same three-family study (WP-0011), comparing the two frozen mappers moved pooled field matches from $42\/92$ to $69\/92$ (27 gains, no losses), with equal-family means $0.50$ and $0.75$. These are extraction-and-mapping scores, not character-recognition accuracy. A crop policy improves _reading_. It cannot repair a field the mapping fails to locate, so evaluations must hold the mapping fixed or score reading separately.

_Runtime provenance only._ Recent CPU-only work established limited provenance of the runtime and recorded a literal mismatch in one environment value. It contains no recognition output and no observation of efficacy, latency or quality.

_What remains unmeasured._ The target neural readers’ kernels, crop costs, latencies, refinement accuracies and the frequency of genuine printed errors remain unmeasured for the arithmetic-conflict task. An earlier, different Windows OCR fixed-crop task reported 67.77 ms per page and 42/60 critical IDs on 12 fresh pages (WP-0019); these measurements cannot be substituted here. The arithmetic-reread custody study admitted zero physical families (WP-0040). Every number in @sec-worked is constructed.

= The smallest discriminating experiment <sec-smallest>

The immediate customer decision is whether to spend extra compute on a fixed crop before posting an amount or referring it to a human. Freeze a common stable checkpoint, the two independently fitted training recipes, the strongest validation-selected one-shot comparator, the decision loss and a geometry-backed fixed schedule. Select enough independently held-out families to support the decision threshold and critical-risk precision; if infeasible, label the study a feasibility pilot. On each assigned field run the six common-family cells of @eq-train-interaction on the exact same crop bytes, then the matched-cost strong one-shot comparator. The smallest fixed-pixel test for an already frozen recipe is its one-pass versus feedback pair plus the strongest one-shot comparator; those cells alone cannot estimate a training interaction. Keep diagnostic conflict crops and independent population assignments visibly separate.

Adjudicate printing and spatial binding blind to arm. Record the exact literal string, post or abstain, all failures, recoveries and regressions, changed critical posts, row- and column-binding failures, CPU or device cost and end-to-end latency. Evaluate registered control boxes without silently changing untriggered postings. Use @eq-cluster and the calibration audit above for the locked decision. No change in correctness on a finite sample bounds the observed count; the strings or the population effect can still differ. If the upper gain bound excludes the worthwhile threshold or a safety ceiling fails, stop. If estimates are inconclusive, report that outcome. Only after a supported fixed-pixel comparison would a separate experiment compare adaptive and fixed schedules, at controlled costs on independent families, using each reader’s own free-running history. Neither a theorem about information nor a constructed recovery establishes which customer decision will improve.

#v(1em)
#block[
  #set text(size: 9.5pt)
  #strong[Sources and reproducibility.] The original manuscript and finite examples were written by Claude Opus 5.5. The existing eLedgerCare coordinator contributed the revised arguments and experimental design for this paper following the independent Gemini review. The standard-library checker uses only constructed records and published numerical summaries. The project provenance base is #link("https://github.com/jackgumpe/eledgercare/commit/ab87698f28960454c15622015d300e9cb69dc135")[ab87698f28960454c15622015d300e9cb69dc135]\; the manuscript assignment is #link("https://github.com/jackgumpe/eledgercare/commit/b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2")[b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2]. Earlier stock and mapping reports provide context. All new examples are mathematical constructions.
]

#bibliography("refs.bib", title: [References], style: "ieee")
