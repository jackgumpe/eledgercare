#import "style.typ": *

#show: paper.with(
  title: [Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields],
  short: [Paper I · Post-training and output-fed depth],
  date: [Draft of 3 December 2026, prepared for independent referee review],
  keywords: ("autoregressive decoding", "document reading", "recurrent depth", "supervised fine-tuning", "paired evaluation", "Hoeffding bounds"),
  abstract: [
    Two ways of spending more computation on an autoregressive document reader are often discussed as if they were one: conventional supervised post-training of a stable checkpoint, and extra decoder depth at decision time obtained by feeding the output of the final decoder block back through the same block. We treat them as two factors of one design and ask what each can contribute to the _exact_ reading of printed fields. The reader is formalised as a deterministic transition system with explicit cache, guard, support and tie semantics. At preselected positions we compare three arms: the stock step (one physical call of the final block), a same-input duplicate (two calls, content-neutral by construction) and one output-fed repeat (two calls). We prove that the duplicate reproduces the stock trajectory exactly when branches are private and the block is deterministic, give a necessary and sufficient change-of-winner criterion on the allowed support with deterministic ties, and characterise whole-field exactness through each arm's own linked state, including delimiter, length and tokenisation effects. A constructed two-dimensional decoder exhibits, in exact rational arithmetic, a recovery and a regression produced solely by cache divergence after an identical first token, a confidence gate that turns an abstention into a critical wrong posting, and a shared-cache defect that the duplicate exposes. We then specify an architecture-by-training design with matched conventional and depth-aware objectives, family-grouped splits, paired family-level estimands with Hoeffding intervals, explicit training and inference cost accounting, and operational falsifiers. No measured benefit is claimed. The paper closes with the smallest experiment that would discriminate the hypotheses.
  ],
)

= Introduction <sec-intro>

== The question

A modern optical character reader for business documents is frequently an image encoder followed by an autoregressive text decoder that emits a serialisation of the page token by token @li2023trocr. When such a reader misreads a printed amount, two remedies suggest themselves. The first is _conventional supervised post-training_: start from a stable checkpoint, collect adjudicated transcriptions of documents like those that fail, and continue training by gradient descent on the conditional log loss. The second is _additional depth at decision time_: at selected positions, pass the output of the final decoder block through that same block once more before the vocabulary head reads it. The second idea is related to weight-shared and recurrent-depth architectures @dehghani2019 @graves2016act @geiping2025recurrent, but those architectures were _trained_ with recurrence. Retrofitting one repeat into a decoder that never saw its own output as input is a different intervention, and nothing in that literature establishes that it helps.

This paper asks a narrow question. _Can the contribution of conventional post-training and the contribution of one output-fed repeat of the final decoder block to exact printed-field reading be identified separately, and what would count as evidence for or against each?_ We answer by constructing the objects needed to state the question precisely, proving what can be proved about them, exhibiting constructed examples in which each claimed phenomenon occurs, and designing an experiment whose outcome could refute the hypotheses.

== Why the two factors are confounded in practice

Post-training changes parameters; the repeat changes the computation graph. A study that post-trains a model _with_ the repeat in its forward pass and compares it with the untouched stock model changes both at once. Even a study that holds the parameters fixed and compares the stock step with a repeat changes two things: the content of the computation and the amount of computation (an extra block call, extra memory traffic, extra latency). A same-input duplicate, which performs the extra call on the original input and discards it, holds the amount of computation fixed while leaving the content unchanged. It is the natural control for cost and for implementation defects, provided one can prove that it is content-neutral. @sec-arms supplies that proof and shows how it fails when the duplicate shares mutable state.

The endpoint is also easy to confound. Training minimises a teacher-forced conditional log loss, whereas a reader is judged on whether the free-running decoder emits the exact printed value of a field. These objectives disagree in both directions (@sec-tf), and per-token agreement near the start of a field says little about the whole field once the arms' caches diverge (@sec-field).

== Contributions and the status of each claim

We distinguish three kinds of statement throughout. A #status("proved") statement is a theorem whose proof is given here and which holds under its stated assumptions. A #status("worked") statement is a property of a fully specified constructed example, verified in exact rational arithmetic by hand and by the accompanying script; it shows that something _can_ happen and nothing about how often it happens in practice. A #status("hypothesis") is an empirical claim about real readers and documents; none is asserted to be true, and each is paired with an observation that would falsify it.

#figure(
  booktab(
    columns: (auto, 1fr, auto),
    align: (left, left, left),
    header: ([Item], [Content], [Status]),
    [@thm-commit], [Private branches yield exactly one committed transition or a rollback], status("proved"),
    [@thm-dup], [The same-input duplicate reproduces the stock trajectory exactly], status("proved"),
    [@thm-cow], [Change-of-winner criterion on the allowed support, with ties], status("proved"),
    [@thm-field], [Whole-field exactness is determined by the arm's own linked state], status("proved"),
    [@prop-tf], [Teacher-forced loss below $ln 2$ implies exactness; the converse and monotonicity fail], status("proved"),
    [@sec-worked], [Recovery, regression, sharpening and a shared-cache defect in one decoder], status("worked"),
    [@sec-design], [Repeat or post-training improves exact fields on a target population], status("hypothesis"),
  ),
  caption: [Principal claims and their status.],
) <tab-claims>

== Related work

TrOCR established that transformer encoder–decoder readers initialised from pretrained image and text models and trained by supervised maximum likelihood are competitive optical character recognisers @li2023trocr; it is the template for the conventional arm. Teacher forcing @williams1989 trains a recurrent predictor on ground-truth prefixes; the mismatch between training on gold prefixes and decoding on self-generated prefixes motivated scheduled sampling @bengio2015scheduled and sequence-level training @ranzato2016. Universal Transformers @dehghani2019 apply one block repeatedly with shared weights, and adaptive computation time @graves2016act learns how many times to iterate. Geiping et al. @geiping2025recurrent trained a language model from scratch with a recurrent block and scaled test-time computation by iterating it; their model is _purpose-trained_ for recurrence and is not an optical reader, so their results are not evidence about retrofitting one repeat into a stock reader. We use AdamW @loshchilov2019 (a variant of Adam @kingma2015) and optionally low-rank adapters @hu2022lora as the concrete optimiser and parameterisation of the conventional arm. Model-selection bias on validation data is analysed by Cawley and Talbot @cawley2010. Our confidence statements use Hoeffding's inequality @hoeffding1963 and Holm's multiplicity procedure @holm1979.

= Documents, families, fields and labels <sec-data>

== Families and the target population

Documents are not exchangeable: two invoices from the same issuer, rendered by the same template and printed by the same device, share layout, typeface and degradation. We therefore sample and split at the level of families.

#definition(title: [Family and target population])[
  A _family_ $f$ is a set of documents sharing every attribute that the study declares as a source of dependence, for example issuer, template, rendering engine, print process and scan process. The _target population_ $frak(F)$ is a probability distribution over families, declared before any outcome is observed. A study samples families $f_1, dots, f_m$ independently from $frak(F)$. Within a family, documents and fields may be arbitrarily dependent.
] <def-family>

The choice of $frak(F)$ is substantive. A population of synthetic families rendered from templates seen during development answers a different question from a population of fresh issuers.

== Adjudicated printed fields

#definition(title: [Assigned field and printed label])[
  For each sampled document the study declares, before any arm is run, a finite set of _assigned fields_. Each field $phi$ has a locator (for example table $k$, row $r$, column $c$, or a key such as "Unit price") and a _printed label_ $v_phi$: the character string that is physically printed at that location, as established by adjudication, after a predeclared normalisation $nu$ (for example Unicode NFC and removal of thousands separators). The label is what is printed, not what ought to have been printed: if a printed total disagrees with the sum of its printed items, the label of the total is the printed total.
] <def-field>

Two endpoints that are often conflated must be kept apart. _Literal exactness_ compares the emitted string with $v_phi$ after $nu$. _Value exactness_ compares a parsed value (for example an integer number of cents) and may count "28.5" and "28.50" as equal. We use literal exactness unless a study predeclares otherwise.

== Grouped splits and leakage

#definition(title: [Grouped split and leakage])[
  A _grouped split_ assigns each family wholly to one of the roles train, validation or test. _Leakage_ occurs when any information derived from a test family (its images, labels, near-duplicates rendered from the same template instance, or statistics of its outcomes) influences the fitted parameters, the selected checkpoint, the position rule, any threshold or any reported design choice.
] <def-leak>

#proposition(title: [What a grouped split buys])[
  Suppose test families are sampled independently from $frak(F)$ and independently of the training and validation sample, and every fitted object $theta$ (parameters, checkpoint, thresholds) is a function of the training and validation sample alone. Then conditional on $theta$, the family-level outcomes of the test families are independent and identically distributed, and their sample mean is an unbiased estimator of the population mean outcome of $theta$ on $frak(F)$.
] <prop-split>

#proof[
  Conditional on the training and validation sample, $theta$ is fixed and the test families are an independent sample from $frak(F)$; a fixed function applied to each of them yields independent identically distributed outcomes whose expectation is the population mean. Unbiasedness of the sample mean follows by linearity.
]

The proposition fails as soon as one test document shares a template instance with a training document: the conditional distribution of its outcome given $theta$ is then not the population distribution. A frequent quiet failure is to tune the position rule or the posting threshold while looking at test outcomes; @sec-inference quantifies the resulting optimism.

= The reader as a transition system <sec-reader>

== Tokens, scores, support and ties

Let $cal(V) = {1, dots, |cal(V)|}$ be the vocabulary, carrying the strict total order $prec$ of token indices. At each decoding step the reader produces a _score vector_ $s in (RR union {-infinity})^(cal(V))$; scores are logits measured in nats (natural-logarithm units, defined up to an additive constant). A _guard_ with state $g$ (page counters, a repetition-window cursor, a grammar state) determines a nonempty _allowed support_ $cal(A)(g) subset.eq cal(V)$. A score vector is _valid_ on $cal(A)$ if $s_k$ is finite for every $k in cal(A)$; a NaN or infinite value inside the support makes the step invalid.

#definition(title: [Deterministic greedy winner and margin])[
  For valid $s$ on $cal(A)$, the _winner_ is the earliest maximiser in the tie order,
  $ op("win")(s, cal(A)) = min_(prec) {k in cal(A) : s_k = max_(j in cal(A)) s_j}. $ <eq-win>
  Equivalently, $a = op("win")(s, cal(A))$ if and only if for every $k in cal(A) without {a}$,
  $ s_a > s_k quad "or" quad (s_a = s_k " and " a prec k). $ <eq-win-equiv>
  The _margin_ is $m(s, cal(A)) = s_a - max_(k in cal(A) without {a}) s_k >= 0$, and $m = +infinity$ if $|cal(A)| = 1$. For a rival $j$ we write $m_j = s_a - s_j$.
] <def-win>

== Decoder, cache and head

The decoder has $L$ blocks and residual width $d$. At position $t$, block $ell$ maps its input $x_t^(ell-1) in RR^d$ to an output $x_t^ell in RR^d$ and produces a _cache entry_ $kappa_t^ell$ (the key and value vectors computed from its input, of shape $2 times H times d_h$ for $H$ key–value heads of width $d_h$, with the position $t$ entering through a rotary phase). Writing $C_(<t)^ell = (kappa_1^ell, dots, kappa_(t-1)^ell)$ for the layer-$ell$ cache,
$ (x_t^ell, kappa_t^ell) = B_ell (x_t^(ell-1); C_(<t)^ell, t). $ <eq-block>
Inside $B_ell$ the current position attends to the cached entries and to its own entry $kappa_t^ell$; we call the latter the _current contribution_. The head computes scores
$ s_t = W N(x_t^L), quad W in RR^(|cal(V)| times d), $ <eq-head>
where $N$ is the final normalisation, for example $N(h) = gamma dot.o h \/ sqrt(d^(-1) norm(h)_2^2 + epsilon)$ with learned gain $gamma$. For orientation, the stock reader that motivates this study has $L = 12$, $d = 1280$, $|cal(V)| = 129 thin 280$, a final RMS normalisation and an untied head without bias; these figures come from inspection of its published configuration and play no role in the proofs.

== The pre-token snapshot and the commit

#definition(title: [Decoder state, snapshot and commit])[
  The committed state before position $t$ is $sigma_t = (y_(<t), (C_(<t)^ell)_(ell=1)^L, g_t, zeta_t)$: the emitted tokens, every layer cache, the guard state and any auxiliary state $zeta_t$ (routing indices, position and page counters). Blocks $1, dots, L-1$ at position $t$ are computed once from $sigma_t$; their outputs give the _final-block input_ $a_t := x_t^(L-1)$ and their cache entries. The _native pre-token snapshot_ is $xi_t = (sigma_t, a_t)$. A _step tuple_ $T = (y, kappa, g')$ consists of a token, a final-block cache entry and a guard successor. $op("Commit")(sigma_t, T)$ appends $y$ to the history, appends the already-computed entries to caches $1, dots, L-1$ and $kappa$ to cache $L$, sets $g_(t+1) = g'$ and advances $zeta$ once.
] <def-state>

The stock step computes $(h, kappa) = B_L (a_t; C_(<t)^L, t)$, scores $s = W N(h)$, the winner $y = op("win")(s, cal(A)(g_t))$ and the tuple $(y, kappa, G(g_t, y))$, where $G$ is the guard transition, and commits it.

== Fields, delimiters, end of sequence and length

A field is emitted between an opening and a closing delimiter of the serialisation (for a table cell, the tokens for `<td>` and `</td>`). A predeclared parser $Pi$ maps an emitted token sequence and a locator to either a string or one of four failure codes: _missing_ (the locator is absent, for example because end of sequence was emitted earlier), _unaligned_ (the structure differs so that the locator points to a different cell), _unparseable_ and _truncated_ (the length cap was reached before the closing delimiter). Every failure counts as not exact. Consequently the exactness indicator
$ Y_phi = bb(1)[Pi(y) = v_phi] $ <eq-exact>
is defined for every assigned field in every arm, and no field ever leaves the denominator.

= Three arms at preselected positions <sec-arms>

== Definitions

A _position rule_ selects the set $P$ of positions at which an arm departs from the stock step. The rule is fixed before outputs are observed; whether it may depend on the arm's own state is discussed in @sec-routing. At $t in.not P$ every arm takes the stock step. At $t in P$, write $R$ for the number of _physical_ calls of the final block and $K$ for the number of _output-fed_ repetitions.

#definition(title: [Stock, duplicate and repeat])[
  Let $xi_t = (sigma_t, a_t)$ be the snapshot at $t in P$, and let $"cp"(dot)$ denote a private copy of all mutable state.

  _Stock_ ($K = 0$, $R = 1$): $(h, kappa) = B_L (a_t; C_(<t)^L, t)$; commit $(op("win")(W N(h), cal(A)_t), kappa, G(g_t, y))$.

  _Duplicate_ ($K = 0$, $R = 2$): for branches $b in {0, 1}$ compute $(h^((b)), kappa^((b))) = B_L (a_t; "cp"(C_(<t)^L), t)$ on private copies; select the predeclared branch $b^* = 1$ and commit its tuple.

  _Repeat_ ($K = 1$, $R = 2$): compute
  $ (h^((0)), kappa^((0))) = B_L (a_t; "cp"(C_(<t)^L), t), quad (h^((1)), kappa^((1))) = B_L (h^((0)); "cp"(C_(<t)^L), t), $ <eq-repeat>
  read $s = W N(h^((1)))$, and commit the tuple $(y, kappa^((1)), G(g_t, y))$ with $y = op("win")(s, cal(A)_t)$.
] <def-arms>

Three features of the repeat deserve emphasis. Both calls use the _same_ pre-token cache $C_(<t)^L$ and the _same_ position $t$: the second call does not see $kappa^((0))$ as an extra cached position, which would instead simulate position $t + 1$. The second call's current contribution is computed from its own input $h^((0))$, so the committed entry $kappa^((1))$ generally differs from the stock entry. And the guard support $cal(A)_t = cal(A)(g_t)$ is common to all branches at $t$, because it is a function of the pre-token guard state; branches differ only through scores. A variant that reads the token from $h^((1))$ but commits the stock entry $kappa^((0))$ is a different treatment with less state divergence; a study must say which it runs.

== Type compatibility

#lemma(title: [Type compatibility of the repeat])[
  The repeat of @def-arms is well-defined if and only if (i) $B_L$ accepts inputs in the space of its outputs, $RR^d -> RR^d$, in the same numeric format; (ii) $kappa^((1))$ has the shape, dtype and layout of a layer-$L$ cache entry; (iii) every position-dependent component of the second call (rotary phase, position counters, page or routing indices) is evaluated at $t$ and written only to private state; and (iv) the head and normalisation accept $h^((1)) in RR^d$.
] <lem-type>

#proof[
  Conditions (i) and (iv) are the domain conditions for the composition $W N(B_L (B_L (a_t; dot), dot))$. Condition (ii) is necessary because the commit appends $kappa^((1))$ to a cache whose entries must share one layout; it is sufficient because $kappa^((1))$ is produced by the same parameters as any stock entry. Condition (iii) is necessary because evaluating a positional component at $t+1$ or mutating a shared counter makes the second call a different function from the one in @eq-repeat.
]

Type compatibility is purely syntactic. The repeated block receives $h^((0))$, an element of the right space that lies, in general, outside the distribution of inputs that $B_L$ saw in training (outputs of block $L - 1$). Whether that matters is an empirical question and is the reason the training factor of @sec-design exists.

== Private branches and one committed transition

#theorem(title: [One committed transition or rollback])[
  Assume (P1) each branch reads only the snapshot $xi_t$ and writes only to private scratch disjoint from $sigma_t$ and from other branches, including cache storage, guard state, auxiliary counters and random-number state; (P2) a branch is _valid_ if its call completes and its scores are valid on $cal(A)_t$; and (P3) the arm commits exactly the tuple of the selected branch if it is valid, otherwise performs the predeclared rollback: commit the stock tuple if it is valid, else mark the field failed. Then after position $t$, (a) every cache holds exactly $t$ entries; (b) the guard state equals $G(g_t, y_t)$ for the committed token; and (c) the committed state depends only on $(xi_t, b^*)$ and the branch outputs, not on the order in which the branches were evaluated.
] <thm-commit>

#proof[
  By (P1) the state $sigma_t$ is unchanged when the commit begins, so every cache has $t-1$ entries and the guard state is $g_t$. $op("Commit")$ appends exactly one entry per cache and sets the guard to $G(g_t, y_t)$, giving (a) and (b); a rollback is also a single commit of a single tuple. Since by (P1) no branch can observe another, each branch output is a function of $xi_t$ alone, and the committed tuple is a function of those outputs and $b^*$, giving (c).
]

The privacy assumption is not decorative. Suppose the duplicate's branches share the cache, so that each call appends its entry in place. After position $t$ the final-block cache holds $t + 1$ entries, every later attention average has the wrong denominator, and later tokens can change. @sec-worked exhibits this defect in a fully specified decoder: it turns a correct field into a wrong one, and in another document it produces a confidently wrong posting.

== The duplicate is content-neutral

#theorem(title: [Duplicate equivalence])[
  Assume (D1) determinism: $B_L$ returns identical output bytes whenever its input bytes, cache bytes, position and auxiliary state are identical; and (D2) assumptions (P1)–(P3) of @thm-commit. Then for any predeclared $b^*$ and any position set $P$, the duplicate arm commits the same state as the stock arm at every position. Hence it emits the same tokens, scores and margins, the same field strings and the same posting decisions, and differs from the stock arm only by $|P|$ additional physical calls of the final block and their time and memory.
] <thm-dup>

#proof[
  Induction on $t$. Both arms start from the same $sigma_1$. Suppose $sigma_t^"dup" = sigma_t^"stock"$. If $t in.not P$ both take the stock step from equal states. If $t in P$, by (P1) each branch receives a copy of the stock snapshot, so by (D1) each branch tuple equals the stock tuple; by (P3) the commit applies that tuple. Thus $sigma_(t+1)^"dup" = sigma_(t+1)^"stock"$.
]

#corollary(title: [What a mismatch means])[
  Any observed difference between the stock and duplicate arms on the same input (a token, a committed cache entry, a guard state) refutes (D1) or (D2) for that run. It is evidence of nondeterminism or a defect, not of a treatment effect.
] <cor-dup>

The duplicate therefore serves two purposes. Its cost relative to the stock arm is the cost of one extra call per selected position, so the repeat-versus-duplicate contrast holds physical computation fixed. And it is an implementation test whose expected outcome is known exactly in advance.

== Physical calls and cost

Let $n_P$ be the number of selected positions in a document of $T$ emitted tokens. The stock arm performs $L T$ block evaluations, and the duplicate and repeat arms each perform $L T + n_P$. If every position from the first token of a field through its closing delimiter is selected, a field of $n$ value tokens costs $n + 1$ extra final-block calls. For example, a price serialised as `$`, `28`, `.`, `50` followed by `</td>` costs five. Block evaluations are a device-independent proxy for compute. They do not price the copies of mutable state required for private branches, whose size depends on the implementation (from a single current slot to a full layer cache). That cost must be measured, not assumed.

= When can a repeat change a token? <sec-cow>

The repeat alters scores; a token changes only if the alteration crosses the winner's margin. The following theorem states exactly when that happens on a common support with deterministic ties.

#theorem(title: [Change of winner])[
  Let $s$ and $s' = s + delta$ be valid on a common support $cal(A)$, let $a = op("win")(s, cal(A))$ and, for $j in cal(A) without {a}$, $m_j = s_a - s_j >= 0$.
  + $op("win")(s', cal(A)) = j$ if and only if for every $k in cal(A) without {j}$, either $delta_j - delta_k > s_k - s_j$, or $delta_j - delta_k = s_k - s_j$ and $j prec k$.
  + (Necessity.) If $op("win")(s', cal(A)) = j != a$, then $delta_j - delta_a >= m_j$, with strict inequality when $a prec j$.
  + (Stability.) If $norm(delta)_infinity <= epsilon$ and $m(s, cal(A)) > 2 epsilon$, then $op("win")(s', cal(A)) = a$. If $m(s, cal(A)) = 2 epsilon$, the winner can change only to a rival $j prec a$ with $m_j = 2 epsilon$, $delta_j = epsilon$ and $delta_a = -epsilon$; such a change is possible, so the constant $2$ cannot be reduced.
  + (Support.) If the perturbed support $cal(A)'$ differs from $cal(A)$, part 1 applies on $cal(A)'$; in particular the winner changes whenever $a in.not cal(A)'$.
] <thm-cow>

#proof[
  Part 1 is @eq-win-equiv applied to $s'$, since $s'_j - s'_k = (s_j - s_k) + (delta_j - delta_k)$. For part 2 take $k = a$ in part 1: $delta_j - delta_a > s_a - s_j = m_j$, or equality with $j prec a$; when $a prec j$ equality is excluded. For part 3, $delta_j - delta_a <= 2 epsilon < m(s, cal(A)) <= m_j$ for every rival, contradicting part 2. If $m(s, cal(A)) = 2 epsilon$, part 2 requires $delta_j - delta_a >= m_j >= 2 epsilon$, which with $|delta_j|, |delta_a| <= epsilon$ forces $m_j = 2 epsilon$, $delta_j = epsilon$, $delta_a = -epsilon$ and equality, hence $j prec a$. The example below attains it. Part 4 restates part 1 for $cal(A)'$.
]

#example(title: [The boundary is attained])[
  On $cal(A) = {0, 1}$ with $0 prec 1$, let $s = (1, 2)$, so $a = 1$ and $m = 1$. With $epsilon = 1\/2$ and $delta = (1\/2, -1\/2)$, $s' = (3\/2, 3\/2)$ is a tie, resolved to the earlier token $0$. The winner changed at $m = 2 epsilon$. Had the tie order been reversed, it would not have changed. An exhaustive enumeration over three-token supports with scores in ${0, 1\/2, dots, 2}$ and perturbations in ${-1, -1\/2, dots, 1}$ (15,625 cases, 5,415 winner changes) finds no violation of parts 2 and 3, and 65 changes at exactly $m = 2 epsilon$, all to an earlier rival.
] <ex-boundary>

#corollary(title: [Head geometry])[
  If $s = W N(h)$ and $s' = W N(h')$ with a common support, then $delta_j - delta_a = (w_j - w_a)^top (N(h') - N(h))$, where $w_k$ is row $k$ of $W$. Hence $|delta_j - delta_a| <= norm(w_j - w_a)_2 norm(N(h') - N(h))_2$, and the winner is unchanged whenever $norm(N(h') - N(h))_2 < min_(j != a) m_j \/ norm(w_j - w_a)_2$ (with the strictness of part 2 when $a prec j$).
] <cor-head>

The corollary is a statement in real arithmetic. A deployment in reduced precision must add a rounding allowance to the left side, and any score processor that edits scores before the decision (a repetition penalty, a page guard that writes $-infinity$) must be identical in both arms, or part 4 applies.

#remark(title: [A recorded field with large margins])[
  In an earlier stock observation of a synthetic development work order, the reader emitted the unit price `$28.50` through five predicted positions (`$`, `28`, `.`, `50`, `</td>`). The recorded processed-score margins between the largest and second-largest allowed scores were $10.875$, $15.1875$, $13.5625$, $15.375$ and $13.875$. By part 3 applied position by position along the arm's own path (@cor-linked below), any repeat whose processed scores at those positions differ from the stock scores at the same token prefix by less than $5.4375$ in the maximum norm, with unchanged supports, leaves the field unchanged. More importantly, the stock reading was already exact. On this field a repeat can only preserve the answer or produce a regression. It offers _zero eligible recoveries_. No repeat, duplicate or private branch was executed for it, so the perturbation $epsilon$ is unmeasured.
] <rem-f07>

= Whole-field exactness under free running <sec-field>

A field is a sequence of decisions, and an arm's later decisions are made in that arm's own state. This section makes the dependence exact.

#definition(title: [Encodings and forced linked states])[
  For a printed label $v$ let $Z(v) subset cal(V)^*$ be the set of token sequences whose decoded concatenation is $v$, and let $e$ be the closing delimiter. For an arm $r$ and a start state $sigma_"start"^r$ (the arm's state just after the opening delimiter), and for a token sequence $z = (z_1, dots, z_n)$, define the _forced linked states_ $sigma_1^r = sigma_"start"^r$ and $sigma_(i+1)^r = op("Commit")_r (sigma_i^r, z_i)$, where $op("Commit")_r$ performs arm $r$'s full computation at $sigma_i^r$ (including any branches) but commits the token $z_i$ together with the selected branch's cache entry and the guard successor $G(g, z_i)$. Let $omega_i^r$ be the arm's own winner at $sigma_i^r$.
] <def-forced>

#theorem(title: [Linked-state characterisation of an exact field])[
  Let arm $r$ be deterministic. From $sigma_"start"^r$ the arm emits exactly $v$ followed by $e$, with no failure code, if and only if there is $z in Z(v)$, $z = (z_1, dots, z_n)$, such that $omega_i^r = z_i$ for $i = 1, dots, n$ and $omega_(n+1)^r = e$, all evaluated along the forced linked states of $z$. If such a $z$ exists it is unique: it is the arm's own greedy path. If $|Z(v)| = 1$, the condition need only be checked along the single encoding of $v$.
] <thm-field>

#proof[
  ($arrow.l.double$) Induction on $i$: while the arm's winners equal $z_1, dots, z_(i-1)$, free running commits exactly what forcing commits, so the free-running state equals $sigma_i^r$ and its winner is $omega_i^r = z_i$. At $i = n + 1$ it emits $e$. ($arrow.r.double$) If the arm emits $v$ then $e$, its emitted value tokens form some $z in Z(v)$, and along them its free-running states are the forced linked states, so its winners are those tokens and then $e$. Uniqueness holds because a deterministic arm has exactly one free-running path.
]

Three consequences follow.

#corollary(title: [Linked stability and the limits of first-token agreement])[
  (a) If two arms $r, r'$ share a start state and, at every forced linked state along the stock path $z$, their processed scores at the same token prefix differ by less than half the stock margin (in the maximum norm, with common supports), then the two arms emit the same field. (b) Agreement at $i = 1$, or any bound on first-position score differences, implies nothing about $i >= 2$. After a selected position the arms' final-block caches differ ($kappa^((1)) != kappa^((0))$ in general), so $sigma_i^r != sigma_i^(r')$ even when $z_1$ agrees.
] <cor-linked>

#proof[
  (a) follows from @thm-cow part 3 by induction along $z$, using @thm-field. For (b), @sec-worked gives documents on which the first tokens agree and the fields differ.
]

_Tokenisation._ When $|Z(v)| > 1$, checking only the canonical encoding $z^*(v)$ gives a sufficient condition for exactness, not a necessary one. Suppose a vocabulary contains both `17` and the pieces `1` and `7`, with canonical encoding (`17`). If at the first position the reader assigns probability $2\/5$ to `17` and $3\/5$ to `1`, and after `1` assigns $9\/10$ to `7`, then the greedy path is (`1`, `7`), which decodes to `17` and is exact, although the canonical first token is not the arg max. A per-token accuracy measured along canonical encodings would report an error where the field is correct.

_End of sequence, length and alignment._ If end of sequence is allowed and wins before $e$, the field is _missing_ or _truncated_; if the guard forbids it, part 4 of @thm-cow applies, and the winner is taken over a smaller support. If the length cap is reached, the field is _truncated_. In whole-document free running, $sigma_"start"^r$ is itself the result of the arm's free running over the document prefix. If an earlier field changed, the start state differs, and if the structure changed (a merged or split cell), the parser's locator may land on a different cell. That is the _unaligned_ code. All of these are outcomes, counted in the denominator, not exclusions.

= A worked decoder <sec-worked>

We now specify a decoder small enough to verify by hand. Every number below is reproduced exactly by the accompanying script `finite-checks.py`. The example demonstrates possibilities; it says nothing about frequencies in real readers.

== Specification

The width is $d = 2$, the vocabulary is $cal(V) = {"1", "7", "|"}$ with order $"1" prec "7" prec "|"$, and "|" is the closing delimiter. A field has at least one digit, so $cal(A) = {"1", "7"}$ at the first step and $cal(A) = {"1", "7", "|"}$ afterwards; at most four steps are allowed. The head rows are
$ w_"1" = (1, 0), quad w_"7" = (0, 1), quad w_"|" = (-1, -1), $ <eq-toy-head>
with $N$ the identity. The final block averages the cache together with its own current contribution:
$ B(x; C) = (I + U) x + 1/(|C| + 1) (sum_(c in C) c + x), quad I + U = mat(1\/2, 1; 1\/2, 3\/2), $ <eq-toy-block>
and its cache entry is its input, $kappa = x$. The prompt leaves one cache entry $c_0 = (1, 3)$. Earlier layers are summarised by the final-block input $a_t = p_t + e(y_(t-1))$, where $p_t in RR^2$ is the document's visual evidence at step $t$, $e("1") = (0, 2)$, $e("7") = (3, 1)$, and $e = 0$ before the first digit. The repeat is applied at the first digit only, $P = {1}$. A field is _posted_ if every step margin is at least $tau = 1$, otherwise the reader abstains.

The three documents have evidence $(p_1; p_2; p_3)$ equal to $(2,-2); (2,-1); (-4,-4)$ for A, $(0,3); (0,-2); (-4,-4)$ for B and $(3,1); (2,-3); (-4,-4)$ for C, with printed labels 17, 71 and 17 respectively.

#figure(
  booktab(
    columns: (auto, auto, auto, auto, auto, auto),
    align: (left, left, left, center, left, left),
    header: ([Doc.], [Label], [Arm], [Field], [Margins, steps 1–3], [Outcome at $tau = 1$]),
    [A], [17], [stock = duplicate], [11], [$2, 1\/2, 25\/2$], [abstain],
    [], [], [repeat], [17], [$3\/4, 1\/6, 87\/8$], [abstain (field exact)],
    [], [], [shared-cache defect], [11], [$2, 5\/4, 61\/5$], [*wrong posting*],
    [B], [71], [stock = duplicate], [71], [$4, 1\/6, 49\/4$], [abstain (field exact)],
    [], [], [repeat], [77], [$27\/4, 1\/6, 57\/8$], [abstain],
    [], [], [shared-cache defect], [77], [$4, 1\/2, 49\/5$], [abstain],
    [C], [17], [stock = duplicate], [71], [$1\/2, 10\/3, 21\/2$], [abstain],
    [], [], [repeat], [71], [$15\/4, 5\/2, 35\/4$], [*wrong posting*],
    [], [], [shared-cache defect], [71], [$1\/2, 13\/4, 48\/5$], [abstain],
  ),
  caption: [The worked decoder on three documents. "Field" is the emitted string before the delimiter; step 3 emits "|" in every row. The stock and duplicate rows are identical, as @thm-dup requires. Physical final-block calls per field are 3 for the stock arm and 4 for the duplicate, repeat and defective arms.],
) <tab-toy>

== Document A: recovery through the cache alone

At step 1, $a_1 = p_1 = (2, -2)$ and $C = (c_0)$. Then $(I + U) a_1 = (-1, -2)$ and the attention average is $((1,3) + (2,-2))\/2 = (3\/2, 1\/2)$, so $h^((0)) = (1\/2, -3\/2)$. The scores for ("1", "7") are $(1\/2, -3\/2)$, so the stock arm emits "1" with margin $2$ and commits $kappa = a_1 = (2, -2)$. The repeat computes $(I+U) h^((0)) = (-5\/4, -2)$ and the average $((1,3) + (1\/2, -3\/2))\/2 = (3\/4, 3\/4)$, so $h^((1)) = (-1\/2, -5\/4)$. It also emits "1", now with margin $3\/4$, but commits $kappa^((1)) = h^((0)) = (1\/2, -3\/2)$.

At step 2 both arms see the same input $a_2 = p_2 + e("1") = (2, 1)$ with $(I+U) a_2 = (2, 5\/2)$. The arms now differ only in one cache entry. The stock average is $((1,3) + (2,-2) + (2,1))\/3 = (5\/3, 2\/3)$, giving $h = (11\/3, 19\/6)$ and scores $(11\/3, 19\/6, -41\/6)$. The stock arm emits "1" with margin $1\/2$ and reads 11, which is wrong. The repeat average is $((1,3) + (1\/2,-3\/2) + (2,1))\/3 = (7\/6, 5\/6)$, giving $h = (19\/6, 10\/3)$ and scores $(19\/6, 10\/3, -13\/2)$. It emits "7" with margin $1\/6$ and reads 17, which is exact. In the notation of @thm-cow, $delta = (-1\/2, 1\/6)$, exactly one third of the cache-entry difference $(-3\/2, 1\/2)$, and the relative movement $delta_"7" - delta_"1" = 2\/3$ exceeds the stock lead $m_"7" = 1\/2$. Since $"1" prec "7"$, strict excess was required and is present.

The first tokens agree, the first-step margins differ ($2$ versus $3\/4$), and the field is recovered _solely_ through the committed cache entry. This is @cor-linked(b) in concrete form.

== Document B: regression by the same mechanism

The first token is "7" in both arms; the repeat raises its margin from $4$ to $27\/4$. At step 2 the stock arm emits "1" by $1\/6$ and reads the correct 71. The repeat's different cache entry tips step 2 to "7" by $1\/6$, giving 77. The same treatment that recovered Document A breaks Document B, and on both the first token was unchanged.

== Document C: wrong-label sharpening and a critical posting

Both arms read 71 where 17 is printed. The stock arm's first margin is $1\/2 < tau$, so it abstains, which is the safe outcome. The repeat raises the first margin to $15\/4$ and every margin is at least $5\/2$, so it _posts_ the wrong value. The exact-field indicator is $0$ in both arms, but a safe abstention has become a critical wrong posting. A treatment that sharpens confidence without improving correctness can therefore look neutral on exactness and still be harmful.

== The shared-cache defect

The defective duplicate appends both branch entries to one cache, so after step 1 the cache has three entries instead of two. On Document B this changes 71 to 77, an error that @cor-dup would detect because the correct duplicate matches the stock arm. On Document A it leaves the string 11 unchanged but raises the margins to $(2, 5\/4, 61\/5)$, so the defective arm _posts_ a wrong value that the stock arm withheld.

== Accounting on the three documents

Without a gate, the repeat recovers A and regresses B, so the exact-field change is $(1 - 1)\/3 = 0$. With the gate at $tau = 1$, neither arm posts a correct value. The stock arm posts nothing, while the repeat posts one wrong value (C). Its coverage rises from $0\/3$ to $1\/3$ and its critical wrong postings from $0$ to $1$. Over a grid of $7^4 = 2401$ evidence pairs $(p_1, p_2)$ with integer coordinates in ${-3, dots, 3}$ and $p_3 = (-4,-4)$, the script confirms @thm-field for both arms and all four two-digit labels with zero mismatches. In 174 of those documents the first token agrees between stock and repeat while the field differs. These counts describe the constructed grid only.

= Teacher-forced loss versus the exact field decision <sec-tf>

Supervised post-training minimises a teacher-forced conditional log loss. For a field with canonical encoding $z^* = (z_1^*, dots, z_n^*)$ followed by $e = z_(n+1)^*$, and with the document prefix forced to its gold serialisation,
$ ell_"TF" (theta; phi) = - sum_(i=1)^(n+1) ln p_theta (z_i^* | X, "prefix", z_(<i)^*) quad "(nats)", $ <eq-tf>
where $p_theta$ is the softmax of the scores and $X$ the page image. The exactness indicator @eq-exact is a different function of $theta$.

#proposition(title: [Loss and exactness])[
  Assume greedy decoding, a field-forced prefix and a unique encoding $|Z(v)| = 1$.
  + $Y_phi = 1$ if and only if $z_i^* = op("win")(s_i, cal(A)_i)$ for every $i = 1, dots, n + 1$, where $s_i$ are the scores at the teacher-forced states. This is a condition on arg maxes, not on the value of $ell_"TF"$.
  + If $ell_"TF" (theta; phi) < ln 2$, then $Y_phi = 1$.
  + Neither direction of monotonicity holds. $ell_"TF"$ can decrease while $Y_phi$ falls from $1$ to $0$, and $Y_phi = 1$ is compatible with $ell_"TF"$ arbitrarily large.
] <prop-tf>

#proof[
  Part 1 is @thm-field for the stock arm, whose forced linked states are the teacher-forced states. For part 2, each summand of @eq-tf is nonnegative, so every term is below $ln 2$, that is $p_theta (z_i^* | dots) > 1\/2$. Then $z_i^*$ has a strictly larger score than every other token in $cal(V)$, a fortiori in $cal(A)_i$ when $z_i^* in cal(A)_i$, and part 1 applies. For part 3, take $n = 1$ with probabilities $(p_1, p_2)$ of the gold value token and of $e$. Before training let $(p_1, p_2) = (11\/20, 3\/5)$, with the rival of $z_1^*$ at $9\/20$: the field is exact and the gold-path probability is $33\/100$, so $ell_"TF" approx 1.1087$. After training let $(p_1, p_2) = (49\/100, 99\/100)$, with the rival at $51\/100$: the gold-path probability rises to $4851\/10000$ and $ell_"TF"$ falls to $approx 0.7234$, but greedy decoding now emits the rival and $Y_phi = 0$. Conversely, with two allowed tokens and gold probability $1\/2 + eta$ at each of $n$ steps, the field is exact while $ell_"TF" approx n ln 2 -> infinity$.
]

For selection the proposition is decisive. A checkpoint chosen by validation loss is not thereby chosen for exact fields; the selector should be the validation exact-field rate under the arm that will be deployed, and loss should be reported beside it rather than in its place.

= Conventional post-training and a depth-aware objective <sec-train>

== The conventional arm, specified

_Data._ Each training document $D$ in training families $frak(F)_"tr"$ supplies its image $X_D$ and the canonical serialisation $y_D^*$ of its adjudicated transcription. Optionally field tokens receive weight $lambda > 1$.

_Objective._ With family weights $omega_f$ (equal by default) and $cal(D)_f$ the documents of family $f$,
$ cal(L)_S (theta) = sum_(f in frak(F)_"tr") omega_f 1/(|cal(D)_f|) sum_(D in cal(D)_f) sum_t lambda_t (-ln p_theta (y_(D,t)^* | X_D, y_(D,<t)^*)). $ <eq-ls>

_Parameterisation._ Split $theta = (theta_"fix", psi)$; only $psi$ is trained. Typical choices are the decoder blocks, or low-rank adapters on attention and feed-forward projections @hu2022lora. The vision encoder is frozen unless declared otherwise.

_Optimiser._ AdamW @loshchilov2019: for a minibatch $cal(B)_k$ sampled by family, with gradient $g_k = nabla_psi hat(cal(L))_(cal(B)_k) (psi_k)$,
$ mu_k = beta_1 mu_(k-1) + (1 - beta_1) g_k, quad nu_k = beta_2 nu_(k-1) + (1 - beta_2) g_k^2, $ <eq-adam1>
$ psi_(k+1) = psi_k - eta_k ( (mu_k \/ (1 - beta_1^k)) / (sqrt(nu_k \/ (1 - beta_2^k)) + epsilon) + lambda_"wd" psi_k ), $ <eq-adam2>
with elementwise operations, a learning-rate schedule $eta_k$ (linear warm-up then cosine decay) and gradient-norm clipping. _One pass_ means every training document is visited once, so the number of steps is $S = ceil(N_"tr" \/ |cal(B)|)$.

_Selector._ Checkpoints are saved at a predeclared grid $cal(K)$ of $M$ steps. The selected checkpoint maximises the family-weighted validation exact-field rate under free running with the deployment arm, with ties going to the earliest step. Validation families are disjoint from training and test families.

_Deployment._ The selected parameters $theta_S$ are frozen and decoded with the stock arm, the same guards and greedy decoding. Nothing is adapted at test time.

_Selection optimism._ Let $hat(A)_k$ be the validation estimate of checkpoint $k$'s population exact rate $A_k$, each a mean of $n_v$ independent family-level values in $[0, 1]$. Hoeffding's inequality and a union bound give
$ bb(P)(max_(k in cal(K)) |hat(A)_k - A_k| >= t) <= 2 M exp(-2 n_v t^2). $ <eq-select>
With $M = 10$, $n_v = 200$ and level $0.05$, $t = 0.1224$. The selected checkpoint's validation score may therefore exceed its population rate by up to $12$ points at that confidence, which is why the reported estimate must come from untouched test families @cawley2010.

== The depth-aware objective with controlled capacity

The depth-aware arm uses @eq-ls with one change in the forward graph. At training positions $t in P_"tr" (D)$, defined from the gold target (for example all value tokens of numeric fields, which is legitimate during training), the scores are read from $N(h_t^((1)))$ of @eq-repeat, and later positions attend to $kappa_t^((1))$ instead of $kappa_t^((0))$ in the final block. Everything else is matched: initial checkpoint, trainable subset $psi$, data and family weights, batch composition and order, optimiser and its hyperparameters, step count, checkpoint grid, random seeds where the framework allows, and the selector (applied with the repeat arm, its deployment arm).

_Capacity._ The repeat is weight-tied, so the two arms have exactly the same number of parameters. The depth-aware arm has effective depth $L + 1$ at selected positions.

_Compute._ Each selected position costs one extra forward and one extra backward pass through the final block, so the depth-aware arm uses more training compute. Two matching conventions bracket the confound. Under _step matching_ (M1) both arms take the same number of steps, and the depth-aware arm uses more compute. Under _compute matching_ (M2) the conventional arm receives additional steps until its compute equals the depth-aware arm's, which changes its schedule. One convention is predeclared as primary and the other is reported as a sensitivity analysis.

_Exposure._ The depth-aware objective is still teacher-forced and its positions are defined from the gold sequence; at deployment the positions come from a decision-time rule (@sec-routing). This is the classical train–test mismatch of teacher forcing @bengio2015scheduled @ranzato2016 and is one reason the design evaluates every trained checkpoint under every arm.

= An architecture-by-training design <sec-design>

== Cells and contrasts

Let $theta_0$ be the stable checkpoint, $theta_S$ the conventional post-trained checkpoint and $theta_D$ the depth-aware one. Let $r in {0, "D", 1}$ denote the stock, duplicate and repeat arms. For each cell let $mu(theta, r)$ be the population exact-field rate on $frak(F)$ with the chosen family weighting (@sec-inference). Every test family is evaluated in all nine cells, so all contrasts below are paired.

#figure(
  booktab(
    columns: (auto, 1fr, 1.25fr),
    align: (left, left, left),
    header: ([Contrast], [Definition], [Question answered]),
    [$Delta_"dup" (theta)$], [$mu(theta, "D") - mu(theta, 0)$], [Implementation check. It is exactly $0$ by @thm-dup.],
    [$Delta_"rep" (theta)$], [$mu(theta, 1) - mu(theta, "D")$], [Depth at a fixed checkpoint, with physical calls held fixed],
    [$Delta_"train"$], [$mu(theta_S, 0) - mu(theta_0, 0)$], [Conventional post-training],
    [$I$], [$Delta_"rep" (theta_S) - Delta_"rep" (theta_0)$], [Does post-training change the value of depth?],
    [$Delta_"obj"$], [$mu(theta_D, 0) - mu(theta_S, 0)$], [Does training with the repeat produce weights that help without it?],
    [$Delta_"rep" (theta_D)$], [$mu(theta_D, 1) - mu(theta_D, "D")$], [Does the depth-aware model need the repeat at inference?],
    [$Delta_"recipe"$], [$mu(theta_D, 1) - mu(theta_S, 0)$], [Deployable recipes compared at the matched training budget],
  ),
  caption: [Contrasts of the $3 times 3$ design.],
) <tab-contrasts>

_Identification._ Conditional on the trained checkpoints, each contrast is a difference of two population means of paired family-level outcomes and is identified by the corresponding mean of family-level differences (@prop-split). Training is itself random (seeds, data order). With one seed per recipe, conclusions concern those checkpoints. To generalise over training randomness, train $R$ seeds per recipe and treat the seed as a random factor; the between-seed spread is then part of the uncertainty.

== Fixed-position diagnosis versus free-running routing <sec-routing>

Two different position rules answer two different questions.

_Fixed-position diagnosis._ The document prefix is forced to gold up to the field, and $P$ consists of the field's value and delimiter positions as known from the gold serialisation. By @thm-field this measures the conditional effect of the repeat on a field given a correct prefix. It uses gold information and is not deployable.

_Free-running routing._ A routing function $rho(sigma_t) in {0, 1}$ is computed from _permitted decision-time data_ only. These are the arm's own emitted tokens (for example a grammar state "inside a numeric table cell"), its own scores at $t$ (the first call is always made, so its margin is available for free), its guard and auxiliary state, and the page image. Not permitted are adjudicated labels, outputs of other arms unless they are computed and charged within this arm, any statistic of test outcomes, the identity of a test family, and any parameter tuned on test data. An adaptive rule such as "repeat if the first-call margin is below $tau_"route"$" is permitted.

_Matched policy comparison._ An adaptive rule spends extra calls where they seem needed. To separate _where_ computation is spent from _how much_ is spent, compare it with a budget-matched non-adaptive rule that repeats at numeric positions with a fixed probability $q$, using a content-independent seeded randomisation, with $q$ chosen on validation so that the expected number of repeats per document matches. Both are evaluated free-running on the same test families.

= Estimands, accounting and uncertainty <sec-inference>

== Outcomes and the exact-field change

For each assigned field and arm the outcome is one of: _correct posting_ (C), _wrong posting_ (X, which is critical because a wrong value enters the ledger silently), _abstention_ (A) and _failure_ (Fl, any failure code of @sec-reader). Ungated readers never abstain. The exactness indicator is $Y = bb(1)[O = "C"]$. Comparing a treatment T with a control C over all $N$ assigned fields, a _recovery_ is $Y^"C" = 0, Y^"T" = 1$ and a _regression_ is $Y^"C" = 1, Y^"T" = 0$. With $R$ recoveries and $G$ regressions,
$ hat(Delta) = (R - G) / N $ <eq-delta>
is the pooled exact-field change. Abstentions and failures stay in $N$. Coverage is the fraction of assigned fields posted, and the critical rate is the fraction posted wrong. Because a net change can hide churn, the full $4 times 4$ transition table is reported, including _new_ critical postings (transitions into X).

== Family weighting

With $n_f$ assigned fields in family $f$, the family-level difference is
$ D_f = 1/n_f sum_(i in f) (Y_i^"T" - Y_i^"C") in [-1, 1]. $ <eq-df>
The _equal-family_ estimand is $Delta_"eq" = bb(E)_(f ∼ frak(F)) [D_f]$, estimated by $overline(D) = m^(-1) sum_f D_f$. The _field-weighted_ estimand, conditional on the sampled family sizes, is $Delta_w = sum_f w_f bb(E)[D_f | f]$ with $w_f = n_f \/ sum_g n_g$. They differ when family sizes and effects covary, and the choice must be predeclared. The pooled change @eq-delta is the sample version of $Delta_w$.

== Confidence statements

#proposition(title: [Hoeffding intervals at the family level])[
  If $D_(f_1), dots, D_(f_m)$ are independent with values in $[-1, 1]$, then
  $ bb(P)(|overline(D) - Delta_"eq"| >= t) <= 2 exp(-m t^2 \/ 2), $ <eq-hoeff>
  so $overline(D) plus.minus t_alpha$ with $t_alpha = sqrt(2 ln(2\/alpha) \/ m)$ is a conservative $1 - alpha$ interval. With fixed sizes and weights $w_f$,
  $ bb(P)(abs(sum_f w_f (D_f - bb(E)[D_f | f])) >= t) <= 2 exp(-t^2 \/ (2 sum_f w_f^2)), $ <eq-hoeff-w>
  so unequal sizes act like $m_"eff" = 1 \/ sum_f w_f^2 <= m$ families. Fields within a family may be arbitrarily dependent.
] <prop-hoeff>

#proof[
  Hoeffding's inequality @hoeffding1963 for independent $X_f in [a_f, b_f]$ states $bb(P)(sum_f (X_f - bb(E) X_f) >= s) <= exp(-2 s^2 \/ sum_f (b_f - a_f)^2)$. For @eq-hoeff take $X_f = D_f$, $b_f - a_f = 2$ and $s = m t$, which gives $exp(-2 m^2 t^2 \/ (4 m)) = exp(-m t^2\/2)$; double for two sides. For @eq-hoeff-w take $X_f = w_f D_f$ with range $2 w_f$. Only independence across families is used. By Cauchy–Schwarz, $sum_f w_f^2 >= 1\/m$ when $sum_f w_f = 1$.
]

The interval is conservative and wide. At $alpha = 0.05$ the half-width is $1.3581$ for $m = 4$ (wider than the whole range, so it says nothing), $0.3507$ for $m = 60$ and $0.1358$ for $m = 400$. With a Bonferroni correction for four co-primary contrasts it is $0.1593$ at $m = 400$. A half-width of $0.05$ needs $2952$ families ($4061$ with the correction), and $0.01$ needs $73 thin 778$. Holm's procedure @holm1979 may replace Bonferroni. Variance-adaptive intervals can be much narrower when discordance is rare, but they must be predeclared.

For direction alone, a sign test on discordant families is exact and far more economical. Among $D$ families with $D_f != 0$, under the null that each is a recovery-dominated family with probability at most $1\/2$ independently, the number $R_+$ of positive families satisfies $bb(P)(R_+ >= r) <= sum_(k >= r) binom(D, k) 2^(-D)$. For example, $7$ positive of $8$ gives $9\/256$ and $3$ of $4$ gives $5\/16$.

== A worked accounting example

The following constructed table (not data) has four families of sizes $1, 2, 3, 6$ and $N = 12$ assigned fields.

#figure(
  booktab(
    columns: (auto, 1fr, auto),
    align: (left, left, left),
    header: ([Family], [Outcomes (control $->$ treatment)], [$D_f$]),
    [$f_1$], [A $->$ C], [$1$],
    [$f_2$], [C $->$ C; X $->$ C], [$1\/2$],
    [$f_3$], [C $->$ X; A $->$ A; Fl $->$ C], [$0$],
    [$f_4$], [C $->$ C; C $->$ C; A $->$ X; C $->$ C; C $->$ Fl; X $->$ C], [$0$],
  ),
  caption: [Constructed paired outcomes. C correct posting, X wrong posting, A abstention, Fl failure.],
) <tab-account>

There are $R = 4$ recoveries (A$->$C, X$->$C twice, Fl$->$C) and $G = 2$ regressions (C$->$X, C$->$Fl), so $hat(Delta) = 2\/12 = 1\/6$, while $overline(D) = (1 + 1\/2 + 0 + 0)\/4 = 3\/8$. The weighting changes the answer by more than a factor of two. Exact postings rise from $6$ to $8$ and coverage from $8\/12$ to $10\/12$. Critical wrong postings stay at $2$, yet two old ones were repaired and two new ones were created (C$->$X and A$->$X), which a net count conceals. The size weights are $(1\/12, 1\/6, 1\/4, 1\/2)$, so $sum w_f^2 = 25\/72$ and $m_"eff" = 72\/25 = 2.88$. With four families no interval is informative.

== Selected subsets cannot establish population efficacy

If only fields satisfying a criterion $S$ are evaluated (stock wrong, stock margin below a threshold, an arithmetic conflict), the estimate targets $bb(E)[D | S]$, while the population change is
$ Delta = bb(P)(S) bb(E)[D | S] + bb(P)(not S) bb(E)[D | not S]. $ <eq-decomp>
If $S$ is "stock wrong", only recoveries are possible inside $S$ and every regression is excluded by construction. In autoregressive reading there is a second trap. A repeat applied inside $S$ changes the committed state and can alter _later_ fields outside $S$ (@cor-linked), so $bb(E)[D | not S] = 0$ cannot be assumed even for fields where no repeat was applied. Population efficacy needs a random sample of all assigned fields with both arms run free.

_Post-selection._ Choosing among $M$ position rules or thresholds by test performance inflates the reported maximum in the manner of @eq-select. Selection belongs on validation families. If it must be made on test data, the level must be divided by $M$ and the selection reported.

= Costs, latency and a decision policy <sec-cost>

_Inference cost_, in device-independent units, is block evaluations per document ($L T$ for stock and $L T + n_P$ for duplicate and repeat), plus bytes of private branch state per selected position. _Latency_ is wall-clock time per page measured prospectively on declared hardware and software, with median and 95th percentile and warm and cold starts reported separately. _Training cost_ is token positions processed times forward and backward block evaluations ($+|P_"tr"|$ final-block passes per document for the depth-aware arm), with accelerator hours measured prospectively. Training cost is paid once and amortised over deployment volume; inference cost recurs on every page. This paper reports no latency or quality observation.

A decision rule must weigh conditional benefits against latency and critical postings. A hypothetical rule, whose numbers are placeholders to be fixed before data, adopts a treatment for population $frak(F)$ only if all of the following hold.

- (D1) The Holm-adjusted lower bound on $Delta_"eq"$ is at least $delta_"min"$ (for example $0.02$ exact fields per assigned field).
- (D2) The upper bound on the change in critical rate is at most $kappa_"max"$ (for example $0.001$ wrong postings per assigned field).
- (D3) The added inference cost is at most $c_"max"$ block evaluations per page, and the measured 95th-percentile added latency is at most $ell_"max"$ seconds per page.
- (D4) Stock–duplicate parity holds on every test document.

A single utility $U = Delta_"eq" - lambda_X Delta_"crit" - lambda_L Delta_"latency"$ with declared exchange rates is an alternative. The hypothetical thresholds above require tens of thousands of families under @eq-hoeff, which is itself a finding about what such a study can afford to claim.

_Falsifiers._

- (F1) Any stock–duplicate content mismatch refutes the implementation premises (@cor-dup); no efficacy statement may be made from that run.
- (F2) At $theta_0$, for population $frak(F)$ and the declared rule, the hypothesis that the repeat improves exact fields is falsified if the upper bound on $Delta_"rep" (theta_0)$ is below $delta_"min"$, or if regressions significantly outnumber recoveries on discordant families.
- (F3) The hypothesis that depth-aware training beats conventional post-training at matched budget is falsified if the upper bound on $Delta_"recipe"$ is below $delta_"min"$ under the primary matching convention.
- (F4) A treatment fails (D3) on measured latency regardless of quality.

= What earlier project records do and do not show <sec-evidence>

Three earlier records bear on this paper. None measures the effect of either factor.

_A field that was already correct._ The recorded field of @rem-f07 is a unit price on a synthetic development document that had been seen before. The stock reader emitted it exactly, with large processed-score margins at all five positions. It contributes zero eligible recoveries. No duplicate, repeat or private-branch evaluation was executed for it; the number of measured extra native passes is zero. The earlier stock observations did not capture the complete native per-position state a private replay requires. A single exposed development field cannot estimate any population quantity.

_Mapping is not reading._ A controlled three-family diagnosis of a structured-extraction pipeline found that variants with unfamiliar label wording scored $0\/23$ fields and $0\/43$ table cells although all $66$ expected values were present in the reader's raw output. Elsewhere, a mapping change moved pooled field matches from $42\/92$ to $69\/92$ (27 gains, no losses), while the equal-family means moved from $0.50$ to $0.75$. These are extraction-and-mapping scores, not character-recognition accuracy. A field can fail downstream of reading, and neither post-training the reader nor repeating its final block can repair such a failure. A study of the reading factors must hold the mapping fixed across arms or score reading separately. The pooled $42\/92 approx 0.457$ against the equal-family $0.50$ is another instance of the weighting effect.

_Runtime provenance only._ Recent CPU-only work established limited provenance of the runtime (interpreter and launcher identity, environment values) and recorded a literal mismatch in one environment value. It involved no recognition, no model output and no observation of efficacy, latency or quality.

The cited literature has its own limits. TrOCR's results concern supervised training of a different architecture on public benchmarks @li2023trocr. Geiping et al. @geiping2025recurrent trained recurrence into a language model from the start. Neither is evidence about one retrofitted repeat in a stock document reader.

= The smallest discriminating experiment <sec-smallest>

The cheapest observation that separates "a frozen-checkpoint repeat changes exact fields in a net positive direction on this population" from "it changes nothing" and from "it does harm" is the following. It does not test training; the factorial of @sec-design is the subsequent step, justified only by a positive result here.

_Population and sample._ Declare $frak(F)$ and draw $m$ families from material never exposed to any author. In each family, select one assigned numeric field by a predeclared random rule before any arm runs, so that $n_f = 1$ and the equal-family and pooled estimands coincide.

_Arms._ Frozen checkpoint $theta_0$, with stock, duplicate ($b^* = 1$) and repeat. The position rule is free-running: every position whose grammar state is "inside a numeric cell", including its closing delimiter. Decoding is whole-document and free-running, and every failure is counted.

_Step 1, parity._ Compare the complete emitted sequences of stock and duplicate, and their committed final-block entries at selected positions, byte for byte on all $m$ families. Any mismatch stops the experiment (F1).

_Step 2, outcomes._ Record ungated exactness for stock and repeat, the transition table, $R$, $G$ and the number $D$ of discordant families, the posting outcomes at a predeclared gate $tau$, and new critical postings.

_Step 3, decision._ Apply a one-sided sign test at level $0.05$ to the discordant families, and report $(R - G)\/m$ with its Hoeffding interval. Count physical calls exactly, and measure latency if the run is timed on declared hardware.

_Planning (hypothetical)._ If $10%$ of families are discordant and $80%$ of discordant families are recoveries, the test rejects with probability $0.48$ at $m = 100$ and $0.83$ at $m = 200$. If recoveries and regressions are equally likely, it rejects with probability $0.023$ at $m = 100$, within its level. These are planning calculations, not predictions.

_Readings of the outcome._ A parity failure means an implementation or determinism defect, and no efficacy statement may be made. $D = 0$ means the repeat changed no sampled field, which gives no directional evidence and suggests $Delta_"rep" (theta_0)$ is small. $R <= G$ falsifies a frozen-checkpoint benefit for this population and rule. A significant excess of recoveries, without an increase in new critical postings, justifies the training factorial; it does not justify deployment.

#v(1em)
#block(inset: (x: 0em))[
  #set text(size: 9.5pt)
  #strong[Closing note on provenance.] This draft was written by the eLedgerCare research role eld-owner-probe (Claude Opus 5.5) on branch `research/wp-0048-papers`, starting from repository revision `b592da6f`. The project records consulted were read-only: the coordinator verification of the controlled structured-coverage diagnosis (2026-11-17), the one-field feasibility research and verification (2026-11-26), the stock-observer verification (2026-11-27) and the runtime-provenance disposition (2026-12-03). All constructed numbers are reproduced by `finite-checks.py` (Python standard library only). No model, OCR engine, accelerator or document was executed for this paper, and none of its examples is a measurement. An earlier internal edition treated related mechanisms; it is an antecedent only, and no argument here depends on it. Scientific acceptance and any authorisation to run the proposed experiment belong to separate roles and evidence.
]

#bibliography("refs.bib", title: [References], style: "ieee")
