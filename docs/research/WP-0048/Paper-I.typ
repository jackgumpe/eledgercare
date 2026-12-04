#import "style.typ": *

#show: paper.with(
  title: [Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields],
  short: [Paper I · Post-training and output-fed depth],
  date: [Revised edition, 4 December 2026],
  keywords: ("autoregressive decoding", "document reading", "recurrent depth", "supervised fine-tuning", "factorial design", "paired evaluation", "Hoeffding bounds"),
  abstract: [
    Two ways of spending more computation on an autoregressive document reader are often discussed as if they were one: conventional supervised post-training of a stable checkpoint, and extra decoder depth at decision time obtained by feeding the output of the final decoder block back through the same block. We treat them as two factors of one design and ask what each can contribute to the _exact_ reading of printed fields. The reader is formalised as a deterministic transition system with explicit cache, guard, support, tie and commit semantics. At selected positions we compare the stock step, a same-input duplicate (one extra block call, content-neutral by construction) and one output-fed repeat. We prove that private branches yield one committed transition, a rollback or a halt; that the duplicate reproduces the stock trajectory under full step determinism, including state-dependent routing; and a necessary and sufficient change-of-winner criterion on the allowed support with deterministic ties, whose geometric corollary we restrict to score processors that preserve differences. Field-local exactness, including multi-token delimiters, end of sequence, length and tokenisation, is characterised through each arm's own linked states and separated from document-level exactness, which also requires alignment and an intact remainder. A constructed two-dimensional decoder exhibits, in exact rational arithmetic, recovery and regression caused solely by a committed cache entry, a later field that regresses although no repeat touched it, a confidence gate that turns an abstention into a critical wrong posting, and a shared-cache defect that the duplicate exposes. We then specify an architecture-by-training factorial in which conventional and depth-aware post-training start from the same checkpoint with matched data and capacity and declared compute conventions, identify main effects and interactions by paired family-level contrasts, and state estimands, intervals, multiplicity, rare-harm bounds, costs and falsifiers. No measured benefit is claimed. The paper closes with the smallest experiment that would discriminate the hypotheses and states what that experiment cannot answer.
  ],
)

= Introduction <sec-intro>

== The question

A modern optical character reader for business documents is frequently an image encoder followed by an autoregressive text decoder that emits a serialisation of the page token by token @li2023trocr. When such a reader misreads a printed amount, two remedies suggest themselves. The first is _conventional supervised post-training_: start from a stable checkpoint, collect adjudicated transcriptions of documents like those that fail, and continue training by gradient descent on the conditional log loss. The second is _additional depth at decision time_: at selected positions, pass the output of the final decoder block through that same block once more before the vocabulary head reads it. The second idea is related to weight-shared and recurrent-depth architectures @dehghani2019 @graves2016act @geiping2025recurrent, but those architectures were _trained_ with recurrence. Retrofitting one repeat into a decoder that never saw its own output as input is a different intervention, and nothing in that literature establishes that it helps.

This paper asks a narrow question. _Can the contribution of conventional post-training and the contribution of one output-fed repeat of the final decoder block to exact printed-field reading be identified separately, together with their interaction, and what would count as evidence for or against each?_ We answer by constructing the objects needed to state the question precisely, proving what can be proved about them, exhibiting constructed examples in which each claimed phenomenon occurs, and designing an experiment whose outcome could refute the hypotheses.

== Why the two factors are confounded in practice

Post-training changes parameters; the repeat changes the computation graph. A study that post-trains a model _with_ the repeat in its forward pass and compares it with the untouched stock model changes both at once. Even a study that holds the parameters fixed and compares the stock step with a repeat changes two things: the content of the computation and the amount of computation (an extra block call, extra memory traffic, extra latency). A same-input duplicate, which performs the extra call on the original input and commits a result identical to the stock result, holds the amount of computation fixed while leaving the content unchanged. It is the natural control for cost and for implementation defects, provided one can prove that it is content-neutral. @sec-arms supplies that proof and shows how it fails when the duplicate shares mutable state.

The endpoint is also easy to confound. Training minimises a teacher-forced conditional log loss, whereas a reader is judged on whether the free-running decoder emits the exact printed value of a field and whether the rest of the document still parses. These objectives disagree in both directions (@sec-tf). Per-token agreement near the start of a field says little about the whole field once the arms' caches diverge, and exactness of one field says little about the next (@sec-field).

== Contributions and the status of each claim

We distinguish three kinds of statement throughout. A #status("proved") statement is a theorem whose proof is given here and which holds under its stated assumptions. A #status("worked") statement is a property of a fully specified constructed example, verified in exact rational arithmetic by hand and by the accompanying script; it shows that something _can_ happen and nothing about how often it happens in practice. A #status("hypothesis") is an empirical claim about real readers and documents; none is asserted to be true, and each is paired with an observation that would falsify it.

#figure(
  booktab(
    columns: (auto, 1fr, auto),
    align: (left, left, left),
    header: ([Item], [Content], [Status]),
    [@thm-commit], [Private branches yield one committed transition, a rollback or a halt], status("proved"),
    [@thm-dup], [The duplicate reproduces the stock trajectory, including under state-dependent routing], status("proved"),
    [@thm-cow, @cor-head], [Change-of-winner criterion with ties; geometric bound for difference-preserving processors], status("proved"),
    [@thm-field, @prop-doc], [Field-local exactness through the arm's own linked states; document-level decomposition], status("proved"),
    [@prop-tf], [Teacher-forced loss below $ln 2$ implies field-local exactness under four stated premises], status("proved"),
    [@prop-ident, @prop-hoeff], [Paired identification of main effects and interactions; family-level intervals], status("proved"),
    [@sec-worked], [Recovery, regression, spillover to a later field, sharpening and a shared-cache defect], status("worked"),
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

The normalisation need not be injective: if $nu$ removes thousands separators, both "1,000" and "1000" normalise to "1000". Every statement below about the encodings of a label therefore ranges over all strings $u$ with $nu(u) = v_phi$.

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

Let $cal(V) = {1, dots, |cal(V)|}$ be the vocabulary, carrying the strict total order $prec$ of token indices. At each decoding step the head produces a _raw score vector_ in $RR^(cal(V))$; scores are logits measured in nats (natural-logarithm units, defined up to an additive constant). A _score processor_ (for example a repetition penalty) may transform raw scores into the _deciding scores_ $s in (RR union {-infinity})^(cal(V))$ from which the token is chosen. A _guard_ with state $g$ (page counters, a repetition-window cursor, a grammar state) determines a nonempty _allowed support_ $cal(A)(g) subset.eq cal(V)$. A score vector is _valid_ on $cal(A)$ if $s_k$ is finite for every $k in cal(A)$; a NaN or infinite value inside the support makes the step invalid.

#definition(title: [Deterministic greedy winner and margin])[
  For valid $s$ on $cal(A)$, the _winner_ is the earliest maximiser in the tie order,
  $ op("win")(s, cal(A)) = min_(prec) {k in cal(A) : s_k = max_(j in cal(A)) s_j}. $ <eq-win>
  Equivalently, $a = op("win")(s, cal(A))$ if and only if for every $k in cal(A) without {a}$,
  $ s_a > s_k quad "or" quad (s_a = s_k " and " a prec k). $ <eq-win-equiv>
  The _margin_ is $m(s, cal(A)) = s_a - max_(k in cal(A) without {a}) s_k >= 0$, and $m = +infinity$ if $|cal(A)| = 1$. For a rival $j$ we write $m_j = s_a - s_j$.
] <def-win>

== Decoder, cache and head

The decoder has $L$ blocks and residual width $d$. At position $t$, block $ell$ maps its input $x_t^(ell-1) in RR^d$ to an output $x_t^ell in RR^d$ and produces a _cache entry_ $kappa_t^ell$. The cache entry is everything that later positions read from layer $ell$ at position $t$: the key and value vectors computed from the block's input (shape $2 times H times d_h$ for $H$ key–value heads of width $d_h$, with the position entering through a rotary phase) and, in sparse or routed attention, any index or routing entry. Writing $C_(<t)^ell = (kappa_1^ell, dots, kappa_(t-1)^ell)$ for the layer-$ell$ cache and $E$ for read-only conditioning (for example encoder states read by cross-attention; empty when image tokens sit in the cache),
$ (x_t^ell, kappa_t^ell) = B_ell (x_t^(ell-1); C_(<t)^ell, t, E). $ <eq-block>
Inside $B_ell$ the current position attends, under a causal mask of length $t$, to the cached entries and to its own entry $kappa_t^ell$; we call the latter the _current contribution_. The head computes raw scores
$ W N(x_t^L), quad W in RR^(|cal(V)| times d), $ <eq-head>
where $N$ is the final normalisation, for example $N(h) = gamma dot.o h \/ sqrt(d^(-1) norm(h)_2^2 + epsilon_"rms")$ with learned gain $gamma$. For orientation, the stock reader that motivates this study has $L = 12$, $d = 1280$, $|cal(V)| = 129 thin 280$, a final RMS normalisation and an untied head without bias; these figures come from inspection of its published configuration and play no role in the proofs.

== The pre-token snapshot and the commit

#definition(title: [Decoder state, snapshot and commit])[
  The committed state before position $t$ is $sigma_t = (y_(<t), (C_(<t)^ell)_(ell=1)^L, g_t, zeta_t)$: the emitted tokens, every layer cache, the guard state and any auxiliary state $zeta_t$ (position and page counters, routing state outside the caches). Blocks $1, dots, L-1$ at position $t$ are computed once from $sigma_t$; their outputs give the _final-block input_ $a_t := x_t^(L-1)$ and their cache entries. The _native pre-token snapshot_ is $xi_t = (sigma_t, a_t)$. A _step tuple_ $T = (y, kappa, g')$ consists of a token, a final-block cache entry and a guard successor. $op("Commit")(sigma_t, T)$ appends $y$ to the history, appends the already-computed entries to caches $1, dots, L-1$ and $kappa$ to cache $L$, sets $g_(t+1) = g'$ and advances $zeta$ once.
] <def-state>

The stock step computes $(h, kappa) = B_L (a_t; C_(<t)^L, t, E)$, deciding scores $s$ from $W N(h)$, the winner $y = op("win")(s, cal(A)(g_t))$ and the tuple $(y, kappa, Gamma (g_t, y))$, where $Gamma$ is the guard transition, and commits it.

== Fields, delimiters, end of sequence and length

A field is emitted between an opening and a closing delimiter of the serialisation (for a table cell, the strings `<td>` and `</td>`, each possibly several tokens). A predeclared parser $Pi$ maps the complete emitted token sequence and a locator to either a string or one of five failure codes: _missing_ (the locator is absent, for example because end of sequence was emitted earlier), _unaligned_ (the structure differs so that the locator points to a different cell), _unparseable_, _truncated_ (the length cap was reached before the closing delimiter) and _halted_ (decoding stopped on an invalid step, @thm-commit). Every failure counts as not exact. Consequently the exactness indicator
$ Y_phi = bb(1)[Pi(y) = v_phi] $ <eq-exact>
is defined for every assigned field in every arm, and no field ever leaves the denominator.

= Three arms at selected positions <sec-arms>

== Definitions

A _position rule_ selects the positions at which an arm departs from the stock step. It may be a fixed set $P$, or a deterministic function of the arm's committed state and first-call scores (@sec-routing). At an unselected position every arm takes the stock step. At a selected position an arm evaluates a finite list of _candidate branches_. A branch is a fixed finite sequence of final-block calls that reads only the snapshot $xi_t$ and the branch's private scratch, and it returns a step tuple. We write $Q$ for the number of _physical_ final-block calls at the position and $K$ for the number of _output-fed_ repetitions.

#definition(title: [Stock, duplicate and repeat])[
  Let $xi_t = (sigma_t, a_t)$ be the snapshot at a selected position, and let $"cp"(dot)$ denote a private copy of all mutable state.

  _Stock_ ($K = 0$, $Q = 1$): one branch with one call $(h, kappa) = B_L (a_t; C_(<t)^L, t, E)$; commit $(op("win")(s, cal(A)_t), kappa, Gamma (g_t, y))$.

  _Duplicate_ ($K = 0$, $Q = 2$): two branches $b in {0, 1}$, each one call $(h^((b)), kappa^((b))) = B_L (a_t; "cp"(C_(<t)^L), t, E)$ on its own private copy; select the predeclared branch $b^* = 1$.

  _Repeat_ ($K = 1$, $Q = 2$): one branch with two sequential calls on one private copy,
  $ (h^((0)), kappa^((0))) = B_L (a_t; "cp"(C_(<t)^L), t, E), quad (h^((1)), kappa^((1))) = B_L (h^((0)); "cp"(C_(<t)^L), t, E), $ <eq-repeat>
  with deciding scores from $W N(h^((1)))$; select the tuple $(y, kappa^((1)), Gamma (g_t, y))$ with $y$ the winner on $cal(A)_t$.

  In every arm the first call of branch $0$ is the stock call. Its tuple, the _stock tuple_, is therefore available for rollback without any further call.
] <def-arms>

Three features of the repeat deserve emphasis. Both calls use the _same_ pre-token cache $C_(<t)^L$, the _same_ position $t$ and the same read-only conditioning $E$: the second call does not see $kappa^((0))$ as an extra cached position, which would instead simulate position $t + 1$. The second call's current contribution is computed from its own input $h^((0))$, so the committed entry $kappa^((1))$ generally differs from the stock entry. And the guard support $cal(A)_t = cal(A)(g_t)$ is common to all branches at $t$, because it is a function of the pre-token guard state; branches differ only through scores. A variant that reads the token from $h^((1))$ but commits the stock entry $kappa^((0))$ is a different treatment with less state divergence; @sec-commitvar shows that the choice matters, and a study must say which it runs.

== Type compatibility

#lemma(title: [Type compatibility of the repeat])[
  The repeat of @def-arms is a well-defined map from snapshots to step tuples of the stock type if and only if (i) $B_L$ accepts inputs in the space of its outputs, $RR^d -> RR^d$, in the same numeric format; (ii) $kappa^((1))$ has the shape, dtype and layout of a layer-$L$ cache entry, including any index or routing component; (iii) every position-dependent or read-only input of the second call (rotary phase, the causal mask of length $t$, cross-attention memory $E$, position, page and routing counters) is the one the first call used at position $t$, read from the snapshot, and everything the second call writes goes to private scratch; and (iv) the head and normalisation accept $h^((1)) in RR^d$.
] <lem-type>

#proof[
  Conditions (i) and (iv) are the domain conditions for the composition $W N(B_L (B_L (a_t; dot), dot))$. Condition (ii) is necessary because the commit appends $kappa^((1))$ to a cache whose entries must share one layout, and sufficient because $kappa^((1))$ is produced by the same parameters as any stock entry. Condition (iii) is necessary because evaluating any positional or read-only input at another position, or mutating shared state, makes the second call a different function from the one in @eq-repeat; together with (i), (ii) and (iv) it is sufficient, since the composition is then a function of the snapshot alone.
]

Type compatibility is purely syntactic. The repeated block receives $h^((0))$, an element of the right space that lies, in general, outside the distribution of inputs that $B_L$ saw in training (outputs of block $L - 1$). Whether that matters is an empirical question and is the reason the training factor of @sec-design exists.

== Private branches and one committed transition

#theorem(title: [One committed transition, a rollback or a halt])[
  Assume (P1) each branch reads only the snapshot $xi_t$ and its own private scratch, which is disjoint from $sigma_t$ and from every other branch, including cache storage, guard state, auxiliary counters and random-number state, and the calls inside a branch run in the branch's declared order; (P2) a branch is _valid_ if its calls complete and its deciding scores are valid on $cal(A)_t$; and (P3) the arm commits the selected branch's tuple if that branch is valid; otherwise it commits the stock tuple if the stock call is valid (rollback); otherwise it _halts_: nothing is committed, decoding of the document stops, and the current field and every later field receive the failure code _halted_. Then:
  + if a tuple is committed, every cache holds exactly one entry more than in $sigma_t$, and the guard state is $Gamma (g_t, y_t)$ for the committed token;
  + if the arm halts, the retained state is exactly $sigma_t$;
  + the outcome (the committed state, or the halt) is a function of $xi_t$ and $b^*$ alone, whatever order the different branches were evaluated in.
] <thm-commit>

#proof[
  By (P1) no branch writes to $sigma_t$, so $sigma_t$ is unchanged when the commit decision is taken. A commit is a single application of $op("Commit")$ to a single tuple, which appends one entry per cache and sets the guard to $Gamma (g_t, y_t)$; this gives part 1, for the selected tuple and for the rollback alike. If the arm halts, nothing is applied, which gives part 2. By (P1) each branch's output is a function of $xi_t$ and its own declared call sequence, not of any other branch, so the validity flags and tuples are the same in every evaluation order; the rule (P3) is a function of those flags, the tuples and $b^*$, which gives part 3. The stock tuple used by the rollback is the output of branch $0$'s first call (@def-arms), so the rollback needs no further call and leaves $Q$ unchanged.
]

The privacy assumption is not decorative. Suppose the duplicate's branches share the cache, so that each call appends its entry in place. After position $t$ the final-block cache holds two new entries instead of one, every later attention average has the wrong denominator, and later tokens can change. @sec-worked exhibits this defect in a fully specified decoder: it turns a correct field into a wrong one, and in another document it produces a confidently wrong posting.

== The duplicate is content-neutral

#theorem(title: [Duplicate equivalence])[
  Assume (D1) _full step determinism_: every component executed in a decoding step (image encoder and prefill, blocks $1, dots, L$, normalisation, head, score processors, guard transition and position rule) returns identical output bytes whenever its input bytes are identical, including caches, positions, auxiliary state and seeds; (D2) assumptions (P1)–(P3) of @thm-commit; and (D3) the selected positions are a fixed set $P$, or are decided at each $t$ by a deterministic rule $rho(sigma_t, s_t^((0)))$ of the committed state and the first call's deciding scores, or are randomised by a seed that depends only on the document and $t$ and not on the arm. Then for any predeclared $b^*$ the duplicate arm commits the same state as the stock arm at every position, and halts exactly when the stock arm halts. Hence it emits the same tokens, scores and margins, the same field strings and the same posting decisions, and differs from the stock arm only by one additional physical call of the final block at each selected position and its time and memory.
] <thm-dup>

#proof[
  Induction on $t$. Both arms start from the same prompt, so by (D1) the prefill gives the same $sigma_1$. Suppose $sigma_t^"dup" = sigma_t^"stock"$. By (D1) blocks $1, dots, L-1$ give the same $a_t$ and the first final-block call gives the same $s_t^((0))$, so by (D3) both arms make the same selection decision. If $t$ is not selected, both take the stock step from equal inputs. If it is selected, by (P1) each duplicate branch receives a copy of the stock snapshot, so by (D1) each branch tuple equals the stock tuple, with equal validity; by (P3) the duplicate commits that tuple, or halts exactly when the stock step is invalid. Thus $sigma_(t+1)^"dup" = sigma_(t+1)^"stock"$.
]

#corollary(title: [What a mismatch means])[
  Any observed difference between the stock and duplicate arms on the same input (a token, a committed cache entry, a guard state, a halt) refutes (D1), (D2) or (D3) for that run. It is evidence of nondeterminism or a defect, not of a treatment effect.
] <cor-dup>

Determinism must hold for the whole step, not only for the repeated block: a nondeterministic prefill or reduction order in an earlier block breaks the induction at its first step. The duplicate therefore serves two purposes. Its cost relative to the stock arm is the cost of one extra call per selected position, so repeat and duplicate match the number of final-block evaluations at a selected position. Actual free-running document totals can differ if the arms reach different lengths or select different positions. And it is an implementation test whose expected outcome is known exactly in advance.

== Physical calls and cost

Let $n_P$ be the number of selected positions in a document of $T$ emitted tokens. The stock arm performs $L T$ block evaluations, and the duplicate and repeat arms each perform $L T + n_P$. If every position from the first token of a field through the last token of its closing delimiter is selected, a field of $n$ value tokens and a $q$-token delimiter costs $n + q$ extra final-block calls. For example, a price serialised as `$`, `28`, `.`, `50` followed by a one-token `</td>` costs five. Block evaluations are a device-independent proxy for compute. They do not price the copies of mutable state required for private branches, whose size depends on the implementation (from a single current slot to a full layer cache). That cost must be measured, not assumed.

= When can a repeat change a token? <sec-cow>

The repeat alters scores; a token changes only if the alteration crosses the winner's margin. The following theorem states exactly when that happens on a common support with deterministic ties. It concerns deciding scores, whatever processors produced them.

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
  Let $W N(h)$ and $W N(h')$ be raw head scores, and suppose the deciding scores are obtained from them by a processor that preserves differences on the support: an additive shift common to all tokens of $cal(A)$, and masking that removes the same tokens in both cases. Let $a = op("win")(s, cal(A))$, $Delta_N = norm(N(h') - N(h))_2$, and for each rival $j in cal(A) without {a}$ with $w_j != w_a$ (where $w_k$ is row $k$ of $W$) put $beta_j = m_j \/ norm(w_j - w_a)_2$. Then $op("win")(s', cal(A)) = a$ whenever $Delta_N < beta_j$ for every such rival with $j prec a$ and $Delta_N <= beta_j$ for every such rival with $a prec j$. Rivals with $w_j = w_a$ never overtake $a$.
] <cor-head>

#proof[
  A difference-preserving processor leaves $delta_j - delta_a = (w_j - w_a)^top (N(h') - N(h))$, so $delta_j - delta_a <= norm(w_j - w_a)_2 Delta_N$ by Cauchy–Schwarz. By @thm-cow part 2 a change to $j$ needs $delta_j - delta_a >= m_j$ if $j prec a$ and $> m_j$ if $a prec j$; the stated conditions exclude both. If $w_j = w_a$, then $s_j = s_a$ and $delta_j = delta_a$, so $a prec j$ (the tie was resolved to $a$) and the tie persists, again resolved to $a$. Tokens outside $cal(A)$ never win.
]

#remark(title: [Identical processors are not enough])[
  The corollary is a statement in real arithmetic about difference-preserving processors. Applying the _same_ nonlinear processor in both arms does not suffice. Take $w_a = (1, 0)$, $w_j = (0, 1)$, $N(h) = (-1, -5\/2)$ and a repetition penalty with factor $2$ on token $a$ that doubles a negative score and halves a positive one. The deciding scores are $(-2, -5\/2)$, so $a$ wins with margin $1\/2$ and $beta_j = (1\/2)\/sqrt(2) approx 0.3536$. Moving $N(h)$ by $(-3\/10, 0)$, a distance $0.3 < beta_j$, gives raw scores $(-13\/10, -5\/2)$ and deciding scores $(-13\/5, -5\/2)$, and $j$ wins. What remains true is coordinatewise: if each deciding score is an $L_P$-Lipschitz function of its own raw score, then $norm(delta)_infinity <= L_P max_k norm(w_k)_2 Delta_N$ and @thm-cow part 3 applies. Here $L_P = 2$, the guarantee needs $2 dot 0.3 < 1\/4$, and it correctly fails. A deployment in reduced precision must also add a rounding allowance.
] <rem-proc>

#remark(title: [A recorded field with large margins])[
  In an earlier stock-only observation of a synthetic development work order, the reader emitted the unit price `$28.50` through five predicted positions (`$`, `28`, `.`, `50`, `</td>`). The observed processed-score margins between the largest and second-largest allowed scores were $10.875$, $15.1875$, $13.5625$, $15.375$ and $13.875$. These are accepted observations of score values, not qualified native captures (@sec-evidence). By @thm-cow part 3 applied along the stock path (@cor-linked), any arm whose deciding scores at its own forced linked states along that path differ from the stock scores by less than $5.4375$ in the maximum norm, on unchanged supports, emits the same field-local path; document-level exactness additionally needs the rest of the document to parse (@prop-doc). More importantly, the stock reading was already exact. On this field a repeat can only preserve the answer or produce a regression. It offers _zero eligible recoveries_. No repeat, duplicate or private branch was executed for it, so the perturbation is unmeasured.
] <rem-f07>

= Field-local and document-level exactness <sec-field>

A field is a sequence of decisions, and an arm's later decisions are made in that arm's own state. This section makes the dependence exact, first for the field itself and then for the document that contains it.

== Gold encodings and the field-local event

Ordinary tokens have nonempty byte strings, concatenated by $"dec"$. Work in the declared encoding; the delimiter $e$ is a nonempty byte string. EOS, invalid steps and special tokens without declared ordinary output stop an unclosed field as a failure. A decoder state exists after a committed _token_, even when no state exists at the byte ending the opening delimiter. Let $c$ be the suffix already emitted by that token after the opening, possibly empty. The start state is the first real snapshot after that token. No additional decision is needed if the field has also closed inside it.

#definition(title: [Gold encodings, forced linked states and the field-local event])[
  For an ordinary token sequence $zeta$, concatenate $c$ and $"dec"(zeta)$. Let $tau_e (c,zeta)$ be the least prefix length, including zero, by which the first occurrence of $e$ is complete; use $infinity$ if it never completes. At a hit, let $u$ be the bytes preceding the first occurrence and $r_"tail"$ the already-emitted bytes after it in the same prefix. Those trailing bytes are retained by the subsequent parse. Let $V_o$ be the ordinary tokens. For fixed carry $c$ define
  $ cal(Z)_c (v) = { zeta in V_o^*: tau_e (c,zeta)=abs(zeta), nu(u)=v }. $ <eq-gold>
  Here $u$ is defined at the hit and its bytes must decode to a valid value string under the declared encoding. If $e$ is already complete in $c$, only the empty sequence can qualify. We suppress the fixed subscript $c$ below.   For an arm $r$, a start state $sigma_"start"^r$ (the arm's token-boundary snapshot carrying $c$) and a token sequence $zeta$, the _forced linked states_ are $sigma_1^r = sigma_"start"^r$ and $sigma_(i+1)^r = op("Commit")_r (sigma_i^r, zeta_i)$, where $op("Commit")_r$ performs arm $r$'s full computation at $sigma_i^r$ (including any branches) but commits the token $zeta_i$ together with the selected branch's cache entry and the guard successor $Gamma (g, zeta_i)$. Let $omega_i^r (zeta)$ be the arm's own winner at $sigma_i^r$, or $bot$ only if the step halts (both candidates invalid). A valid rollback uses the stock winner and its stock cache entry. The _field-local event_ $E^r (v)$ holds if the arm's free-running emission from $sigma_"start"^r$, read from carry $c$ until the first closing hit, EOS, failure or the remaining token cap $T_"rem"$, is an element of $cal(Z) (v)$.
] <def-forced>

#lemma(title: [Gold encodings are prefix-free])[
  No element of $cal(Z) (v)$ is a proper prefix of another.
] <lem-prefix>

#proof[
  If $zeta$ is a proper prefix of $zeta'$ and $zeta in cal(Z)_c (v)$, the first closing hit along $zeta'$ already occurred at $abs(zeta)<abs(zeta')$. This contradicts the defining first-hit equality for $zeta'$. The argument includes the empty prefix.
]

#theorem(title: [Linked-state characterisation of the field-local event])[
  Let arm $r$ be deterministic. Then $E^r (v)$ holds if and only if there is $zeta in cal(Z) (v)$ with $|zeta| <= T_"rem"$ such that $omega_i^r (zeta) = zeta_i$ for $i = 1, dots, |zeta|$. If such a $zeta$ exists it is unique: it is the arm's own emission through the delimiter.
] <thm-field>

#proof[
  ($arrow.l.double$) Induction on $i$: while the arm's winners equal $zeta_1, dots, zeta_(i-1)$, free running commits exactly what forcing commits, so the free-running state equals $sigma_i^r$ and its winner is $zeta_i$. No required winner is EOS, since EOS occurs in no gold encoding. For an empty encoding the winner tests are vacuous and the carry already determines the local value. By the first-hit condition, no earlier prefix together with the carry has completed $e$, so the local scanner stops exactly at step $|zeta| <= T_"rem"$, and the emission read so far is $zeta in cal(Z) (v)$. ($arrow.r.double$) If $E^r (v)$ holds, the emission read until the stopping rule is some $zeta in cal(Z) (v)$ of length at most $T_"rem"$, and along it the free-running states are the forced linked states, so the winners are the tokens of $zeta$. Uniqueness: two such sequences are both prefixes of the single emission, so one is a prefix of the other, and @lem-prefix makes them equal.
]

The characterisation covers four failure modes at once. A gold token outside the allowed support cannot be a winner, so guard exclusion makes $E^r (v)$ fail rather than removing the field. If EOS wins before $e$ is complete, the emission is not a gold encoding. If the cap is reached first, $|zeta| > T_"rem"$. If the selected branch is invalid but the stock call is valid, @thm-commit rolls back: $omega_i^r$ is the stock winner, committed with the stock cache entry. Only if both are invalid does the step halt, with $omega_i^r = bot$, which no gold encoding matches.

_Tokenisation and normalisation._ When $|cal(Z) (v)| > 1$, checking only a canonical encoding $zeta^*(v)$ gives a sufficient condition, not a necessary one. Suppose a vocabulary contains both `17` and the pieces `1` and `7`, with canonical encoding (`17`). If at the first position the reader assigns probability $2\/5$ to `17` and $3\/5$ to `1`, and after `1` assigns $9\/10$ to `7`, then the greedy path is (`1`, `7`), which decodes to `17` and is exact, although the canonical first token is not the arg max. A per-token accuracy measured along canonical encodings would report an error where the field is correct. Because $nu$ may be non-injective, $cal(Z) (v)$ also contains the encodings of every normalisation preimage of $v$.

_Boundary examples._ From an empty carry, emit tokens with byte strings `1` and `7|x`. The first hit gives $u="17"$ and residual $"x"$; the field is locally exact although its final token does not end in the delimiter. If the token ending the opening already emitted a trailing `1`, only `7|x` remains. A token containing the entire fragment `>17|x` at the end of the opening can close the field without another call. Conversely, if the closing delimiter is `aa` and the content ends in `a`, the intended join can create an earlier overlapping occurrence; the first hit governs. A delimiter-token factorization is available when the correct raw serialization contains no earlier closing hit, the opening and closing boundaries align with token edges on both sides, and the delimiter has a unique legal tokenization. Otherwise @eq-gold handles split and crossing tokens directly.

== From the field to the document

#proposition(title: [Document-level exactness])[
  Assume the parser locates each field at a segment that begins just after an opening delimiter, ends at the first subsequent occurrence of $e$, and returns $nu$ of the segment's content. For field $phi$ in arm $r$, $Y_phi = 1$ if and only if (W) the complete emission parses and locates $phi$ at a segment whose opening determines a real snapshot $sigma_"start"^r$ and carry $c$, and (L) $E^r (v_phi)$ holds from that state. If the parser is _prefix-local_ (the value it returns for $phi$ depends only on the emission through the end of $phi$'s segment whenever the complete emission parses), then (W) reduces to "the emission parses and the prefix up to that snapshot places $phi$ at the specified byte offset".
] <prop-doc>

#proof[
  By the assumption on $Pi$, $Pi(y) = v_phi$ holds exactly when the parse succeeds, locates $phi$ at some segment, and that segment's content $u$, read up to the first $e$, satisfies $nu(u) = v_phi$. The last condition says that the minimal token prefix completing the first closing hit, starting from the opening carry, lies in $cal(Z)_c (v_phi)$, which is $E^r (v_phi)$. Under prefix-locality, decisions after the segment can affect $Y_phi$ only through whether the whole emission parses.
]

@thm-field decides (L) from the field's own decisions. (W) depends on decisions before the field, which fix its start state and alignment, and on decisions after it, which can make the document unparseable, truncated or misaligned. @sec-twofield constructs a document in which both arms emit field 1 exactly with positive margins at every step, and the committed cache entry changes the first token after the delimiter.

#corollary(title: [Linked stability and the limits of local agreement])[
  (a) Let the stock arm and an arm $r'$ start field $phi$ from the same state and with the same opening carry, and let $zeta$ be the stock arm's field-local path with step margins $m_i$. If, for every $i <= |zeta|$, the deciding scores of $r'$ at its own forced linked state $sigma_i^(r')(zeta)$ differ from the stock deciding scores at $sigma_i^"stock" (zeta)$ by less than $m_i \/ 2$ in the maximum norm on a common support, then $r'$ emits the same field-local path $zeta$. (b) Agreement at $i = 1$, or any bound on first-position score differences, implies nothing about $i >= 2$; and agreement on a whole field implies nothing about later fields. After a selected position the arms' final-block caches differ ($kappa^((1)) != kappa^((0))$ in general), so $sigma_i^r != sigma_i^(r')$ even when the tokens agree.
] <cor-linked>

#proof[
  (a) By @thm-cow part 3 at each $i$, $omega_i^(r')(zeta) = omega_i^"stock" (zeta) = zeta_i$, and @thm-field gives the field-local path. For (b), @sec-worked gives documents on which the first tokens agree and the fields differ, and a document on which a whole field agrees and the next field differs.
]

_End of sequence, length and alignment in whole-document running._ In whole-document free running, $sigma_"start"^r$ is itself the result of the arm's free running over the document prefix. If an earlier field changed, the start state differs; if the structure changed (a merged or split cell), the parser's locator may land on a different cell, which is the _unaligned_ code. All of these are outcomes, counted in the denominator, not exclusions.

= A worked decoder <sec-worked>

We now specify a decoder small enough to verify by hand. Every number below is reproduced exactly by the accompanying script `finite-checks.py`. The example demonstrates possibilities; it says nothing about frequencies in real readers.

== Specification

The width is $d = 2$, the vocabulary is $cal(V) = {"1", "7", "|"}$ with order $"1" prec "7" prec "|"$, and "|" is the closing delimiter, a single token. A field has at least one digit, so $cal(A) = {"1", "7"}$ at the first step of a field and $cal(A) = {"1", "7", "|"}$ afterwards; at most four steps are allowed. The head rows are
$ w_"1" = (1, 0), quad w_"7" = (0, 1), quad w_"|" = (-1, -1), $ <eq-toy-head>
with $N$ the identity and no score processor. The final block averages the cache together with its own current contribution:
$ B(x; C) = (I + U) x + 1/(|C| + 1) (sum_(c in C) c + x), quad I + U = mat(1\/2, 1; 1\/2, 3\/2), $ <eq-toy-block>
and its cache entry is its input, $kappa = x$. The prompt leaves one cache entry $c_0 = (1, 3)$. Earlier layers are summarised by the final-block input $a_t = p_t + e(y_(t-1))$, where $p_t in RR^2$ is the document's visual evidence at step $t$, $e("1") = (0, 2)$, $e("7") = (3, 1)$, $e("|") = (0, 0)$, and $e = 0$ before the first token. The repeat is applied at the first digit only, $P = {1}$. A field is _posted_ if every step margin is at least $tau = 1$, otherwise the reader abstains.

The three one-field documents have evidence $(p_1; p_2; p_3)$ equal to $(2,-2); (2,-1); (-4,-4)$ for A, $(0,3); (0,-2); (-4,-4)$ for B and $(3,1); (2,-3); (-4,-4)$ for C, with printed labels 17, 71 and 17 respectively.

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

== A later field that no repeat touched <sec-twofield>

Consider a document with two fields, both printed 17, and evidence $(2,-2); (1,0); (-4,-4)$ for field 1 and $(1,1); (1,0); (-4,-4)$ for field 2. The repeat is applied at step 1 only, inside field 1. The stock arm emits `17|17|` with margins $(2, 2\/3, 21\/2; 1\/10, 2\/3, 76\/7)$. The repeat emits `17|71|` with margins $(3\/4, 4\/3, 89\/8; 3\/10, 1\/6, 171\/14)$. Every margin is strictly positive. Field 1 is emitted exactly by both arms, so on the selected field the paired difference is $0$. Field 2, where no repeat was applied, regresses from 17 to 71, a difference of $-1$, because the committed entry $kappa^((1)) = (1\/2, -3\/2) != (2, -2)$ changes the first decision after the delimiter. Under a whole-table parser, the same mechanism could equally make the remainder unparseable or misaligned, so that a field-local exact field is not exact at the document level (@prop-doc). @sec-selected uses this example.

== Committing the stock entry instead <sec-commitvar>

If the repeat reads its token from $h^((1))$ but commits the stock entry $kappa^((0))$, Document A reads 11 (the recovery is lost), Document B reads 71 (the regression is avoided) and Document C still reads 71, with margins $(15\/4, 10\/3, 21\/2)$, and is still posted wrong. On the 2401-document grid the emitted field strings differ between stock and repeat on 517 documents, between stock and this variant on 343, and between repeat and variant on 212. Which entry is committed is a substantive part of the treatment.

= Teacher-forced loss versus the field decision <sec-tf>

Supervised post-training minimises a teacher-forced conditional log loss. For a gold encoding $zeta^* = (zeta_1^*, dots, zeta_n^*) in cal(Z) (v)$, which completes the closing delimiter, and with the document prefix forced to its gold serialisation through the field's opening delimiter,
$ ell_"TF" (theta; phi) = - sum_(i=1)^(n) ln p_theta (zeta_i^* | X, "prefix", zeta_(<i)^*) quad "(nats)", $ <eq-tf>
where $p_theta$ is the softmax of the _raw_ scores over the full vocabulary and $X$ the page image. The field-local event of @def-forced is a different function of $theta$.

#proposition(title: [Loss and the field-local decision])[
  Consider the stock arm under teacher forcing, so that its start state is the gold one. Assume (i) the deciding scores equal the raw scores up to an additive constant on the support (no other score processor); (ii) every gold token is allowed, $zeta_i^* in cal(A)_i$; and (iii) the length is feasible, $n <= T_"rem"$.
  + If moreover (iv) $cal(Z) (v) = {zeta^*}$, then $E(v)$ holds if and only if $zeta_i^* = op("win")(s_i, cal(A)_i)$ for every $i = 1, dots, n$, where $s_i$ are the deciding scores at the teacher-forced states. This is a condition on arg maxes, not on the value of $ell_"TF"$.
  + If $ell_"TF" (theta; phi) < ln 2$, then $E(v)$ holds; (iv) is not needed.
  + Neither direction of monotonicity holds. $ell_"TF"$ can decrease while $E(v)$ is lost, and $E(v)$ is compatible with $ell_"TF"$ arbitrarily large.
  Document-level literal exactness additionally requires condition (W) of @prop-doc. If the endpoint requires a correct post, the predeclared posting gate must also accept the correct literal; an accurate but withheld string is not a correct posting.
] <prop-tf>

#proof[
  For the stock arm, forced linked states along $zeta^*$ are exactly the teacher-forced states, so part 1 is @thm-field with $cal(Z) (v) = {zeta^*}$ and (iii). For part 2, each summand of @eq-tf is nonnegative, so every term is below $ln 2$, that is $p_theta (zeta_i^* | dots) > 1\/2$. The raw score of $zeta_i^*$ is then strictly larger than that of every other token in $cal(V)$; by (i) the same holds for the deciding scores on $cal(A)_i$, and by (ii) $zeta_i^* in cal(A)_i$, so $zeta_i^*$ is the winner at every step. The sufficiency direction of @thm-field, with (iii), gives $E(v)$ without needing uniqueness. For part 3, take $n = 2$ with probabilities $(p_1, p_2)$ of the gold value token and of the delimiter. Before training let $(p_1, p_2) = (11\/20, 3\/5)$, with the rival of $zeta_1^*$ at $9\/20$: the event holds and the gold-path probability is $33\/100$, so $ell_"TF" approx 1.1087$. After training let $(p_1, p_2) = (49\/100, 99\/100)$, with the rival at $51\/100$: the gold-path probability rises to $4851\/10000$ and $ell_"TF"$ falls to $approx 0.7234$, but greedy decoding now emits the rival. Conversely, with two allowed tokens and gold probability $1\/2 + eta$ at each of $n$ steps, the event holds while $ell_"TF" approx n ln 2 -> infinity$.
]

#remark(title: [Each premise is needed])[
  (ii) Let $zeta^* = ("1", "1", "|")$ with gold probability $9\/10$ at each step, so $ell_"TF" = -3 ln(9\/10) approx 0.3161 < ln 2$. A guard that forbids repeating the previous token removes "1" from $cal(A)_2$, and the arm emits "7" at step 2. (i) Let the raw scores at step 1 be $(3, 2.2, -10)$, so the gold probability is $approx 0.6900$ and, with $0.999$ at step 2, $ell_"TF" approx 0.3721$. A repetition penalty of $1.5$ on the gold token lowers its deciding score to $2.0 < 2.2$ and the rival wins. (iii) If the cap leaves fewer than $n$ steps, the field is truncated. (iv) The tokenisation example of @sec-field has a non-canonical exact path, so part 1's condition fails while $E(v)$ holds.
] <rem-premises>

For selection the proposition is decisive. A checkpoint chosen by validation loss is not thereby chosen for exact fields; the selector should be a validation exact-field rate under free running, and loss should be reported beside it rather than in its place.

= Conventional post-training and a depth-aware objective <sec-train>

== A shared starting point and quarantined evaluation

Both post-training recipes start from byte-identical copies of the stable checkpoint $theta_0$, verified by hash; $theta_0$ itself is kept unchanged as the untrained reference. The conventional training pass never executes the repeat. It is an ordinary single-pass supervised fine-tune and can be trained independently of, and in parallel with, the depth-aware recipe, because the two share no mutable state. Each recipe reads only training families. Validation families are read only by the selector, after a trajectory's checkpoints are saved. Test families are read by no process until the selected checkpoints, gates, routing rules and analysis plan are frozen and their hashes recorded. The training-compute matching convention and the inference-compute pairing (duplicate against repeat, @sec-design) are declared before training starts.

== The conventional recipe, specified

_Data._ Each training document $D$ in training families $frak(F)_"tr"$ supplies its image $X_D$ and the canonical serialisation $y_D^*$ of its adjudicated transcription. Optionally, tokens of assigned fields receive weight $lambda_t > 1$ and all other tokens weight $1$.

_Objective._ With family weights $omega_f >= 0$, $sum_f omega_f = 1$ (equal by default), $cal(D)_f$ the training documents of family $f$ and a length-normalised document loss,
$ cal(L)_S (theta) = sum_(f in frak(F)_"tr") omega_f 1/(|cal(D)_f|) sum_(D in cal(D)_f) ell_D (theta), quad ell_D (theta) = (sum_t lambda_t (-ln p_theta (y_(D,t)^* | X_D, y_(D,<t)^*))) / (sum_t lambda_t). $ <eq-ls>
The normalisation by $sum_t lambda_t$ keeps long documents, and larger field weights, from changing a family's share of the objective.

#lemma(title: [One pass with importance weights])[
  Let the $N_"tr"$ training documents be visited once, in a uniformly random order, in minibatches of size $b_"mb"$, and give document $D$ of family $f$ the weight $u_D = N_"tr" omega_f \/ |cal(D)_f|$. For any parameter vector fixed independently of the permutation, at each position in that order, $bb(E)[u_D ell_D (theta)] = cal(L)_S (theta)$, so every minibatch mean of $u_D ell_D$ is an unbiased estimate of $cal(L)_S$, and one pass takes $S = ceil(N_"tr" \/ b_"mb")$ steps.
] <lem-onepass>

#proof[
  Each position of a uniformly random permutation holds a uniformly random document, so $bb(E)[u_D ell_D] = sum_f sum_(D in cal(D)_f) N_"tr"^(-1) (N_"tr" omega_f \/ |cal(D)_f|) ell_D = cal(L)_S$. Linearity extends this to minibatch means at those fixed parameters. Once an optimizer updates its parameters using earlier documents, its next gradient need not be conditionally unbiased under sampling without replacement. The identity defines the weighting objective; it is not a convergence theorem for reshuffled SGD.
]

The weights are all $1$ when $omega_f$ is proportional to $|cal(D)_f|$ (document weighting). Under equal family weights they vary with family size and increase gradient variance. Family-stratified sampling with replacement for a fixed number of steps is also unbiased but is not a single pass. The choice is predeclared and identical in both recipes.

_Parameterisation._ Split $theta = (theta_"fix", psi)$; only $psi$ is trained. Typical choices are the decoder blocks, or low-rank adapters on attention and feed-forward projections @hu2022lora. The vision encoder is frozen unless declared otherwise.

_Optimiser._ AdamW @loshchilov2019: with $g_k$ the gradient with respect to $psi$ of the minibatch mean of $u_D ell_D$ at $psi_k$, first and second moment estimates $sans(m)_k$ and $sans(v)_k$,
$ sans(m)_k = beta_1 sans(m)_(k-1) + (1 - beta_1) g_k, quad sans(v)_k = beta_2 sans(v)_(k-1) + (1 - beta_2) g_k^2, $ <eq-adam1>
$ psi_(k+1) = psi_k - eta_k ( (sans(m)_k \/ (1 - beta_1^k)) / (sqrt(sans(v)_k \/ (1 - beta_2^k)) + epsilon_"adam") + chi psi_k ), $ <eq-adam2>
with elementwise operations, weight-decay coefficient $chi$, a learning-rate schedule $eta_k$ (linear warm-up then cosine decay) and gradient-norm clipping.

_Selector._ Checkpoints are saved at a predeclared grid $cal(K)$ of $M$ steps. Each trajectory's selected checkpoint maximises the _arm-symmetric_ criterion, the mean of its validation equal-family exact-field rates under the stock arm and under the repeat arm (both free running), with ties going to the earliest step. Applying the same criterion to both recipes removes the asymmetry that would arise if each recipe were selected under a different arm. Save also a deployment checkpoint for each trajectory: $theta_S^"dep"$ maximises stock-only validation exactness and $theta_D^"dep"$ maximises repeat-arm validation exactness, with the same candidate grid and earliest-checkpoint tie rule. These answer which conventional or depth-aware recipe to deploy. In the factorial use the arm-symmetrically selected checkpoints $theta_S,theta_D$ throughout, including the main effect of training at fixed stock inference. Report both sets of means if the selected checkpoints differ, and label the selector. The deployment results can include a selection-procedure effect; the factorial interaction uses identical selectors.

_Deployment._ The deployment-selected parameters $theta_S^"dep"$ are frozen and decoded with the stock arm, the same guards and greedy decoding. Nothing is adapted at test time.

_Selection optimism._ Let $hat(A)_k$ be the validation estimate of checkpoint $k$'s population criterion $A_k$, each a mean of $n_v$ independent family-level values in $[0, 1]$. Hoeffding's inequality and a union bound give
$ bb(P)(max_(k in cal(K)) |hat(A)_k - A_k| >= t) <= 2 M exp(-2 n_v t^2). $ <eq-select>
With $M = 10$, $n_v = 200$ and level $0.05$, $t = 0.1224$. The selected checkpoint's validation score may therefore exceed its population value by up to $12$ points at that confidence, which is why the reported estimate must come from untouched test families @cawley2010. With unequal family weights $w_f$ in the validation mean, $n_v$ is replaced by $1 \/ sum_f w_f^2$.

== The depth-aware recipe with controlled capacity

_Forward graph._ The depth-aware recipe uses @eq-ls with one change. At training positions $t in P_"tr" (D)$, defined from the gold target as the value tokens of numeric fields together with the tokens of their closing delimiters (the same syntactic rule that deployment applies to its own history; realized positions can differ), the scores are read from $N(h_t^((1)))$ of @eq-repeat, and later positions attend to $kappa_t^((1))$ instead of $kappa_t^((0))$ in the final block. Everything else is matched: initial checkpoint, trainable subset $psi$, data, weights and document order, optimiser and its hyperparameters, step count, checkpoint grid, random seeds where the framework allows, and the selector.

_Loss of sequence parallelism._ In the stock graph every layer-$L$ cache entry is a function of block $L - 1$'s output and is available for all positions at once. In the depth-aware graph, $kappa_t^((1))$ is computed from $h_t^((0)) = B_L (a_t; C_(<t)^L, t, E)$, which depends on the earlier entries of $P_"tr" (D)$. The final block therefore forms a serial chain of length $|P_"tr" (D)|$ within each document, while blocks $1, dots, L-1$ stay parallel.

_Gradient._ The recipe uses the exact gradient of its own teacher-forced loss, including the paths through $kappa_t^((1))$ into later positions (backpropagation through the serial chain). A variant that treats $kappa_t^((1))$ as a constant in later positions is a different algorithm with a different gradient. If it is used, it must be declared and labelled as such.

_Capacity._ The repeat is weight-tied, so the two recipes have exactly the same number of parameters. The depth-aware recipe has effective depth $L + 1$ at selected positions.

_Compute._ Each selected position adds one forward and one backward final-block evaluation, about three forward-equivalents under the usual convention that a backward pass costs two, and the serial chain reduces parallelism and raises activation memory. Wall-clock time and memory must therefore be measured, not inferred from block counts. Two matching conventions bracket the confound. Under _step matching_ (M1) both recipes take the same number of steps, and the depth-aware recipe uses more compute. Under _compute matching_ (M2) the conventional recipe receives additional steps until its compute equals the depth-aware recipe's. This changes three things at once: the step count, the schedule horizon, and data repetition beyond one pass. No convention matches compute without changing something else. One is predeclared as primary and the other is reported as a sensitivity analysis.

_Exposure._ The depth-aware objective is still teacher-forced and its positions are defined from the gold sequence; at deployment the positions come from a decision-time rule (@sec-routing). This is the classical train–test mismatch of teacher forcing @bengio2015scheduled @ranzato2016 and is one reason the design evaluates every trained checkpoint under every arm.

= An architecture-by-training design <sec-design>

== Cells and contrasts

Let $theta_0$ be the stable checkpoint, $theta_S$ the selected conventional checkpoint and $theta_D$ the selected depth-aware one. Let $r in {0, "dup", 1}$ denote the stock, duplicate and repeat arms. For each cell let $mu(theta, r)$ be the population equal-family exact-field rate on $frak(F)$ (@sec-inference). Every test family is evaluated in all nine symmetrically selected factorial cells and in the additional deployment-selected comparisons below. The same family contributes all paired differences.

#figure(
  booktab(
    columns: (auto, 1fr, 1.15fr),
    align: (left, left, left),
    header: ([Contrast], [Definition], [Question answered]),
    [$Delta_"dup" (theta)$], [$mu(theta, "dup") - mu(theta, 0)$], [Implementation check. It is exactly $0$ by @thm-dup.],
    [$Delta_"rep" (theta)$], [$mu(theta, 1) - mu(theta, "dup")$], [Depth at a fixed checkpoint; calls matched per selected position],
    [$Delta_"train"$], [$mu(theta_S^"dep", 0) - mu(theta_0, 0)$], [Deployment-selected conventional training],
    [$I_S$], [$Delta_"rep" (theta_S) - Delta_"rep" (theta_0)$], [Does conventional post-training change the value of depth?],
    [$Delta_"obj"$], [$mu(theta_D, 0) - mu(theta_S, 0)$], [Does training with the repeat give weights that help without it?],
    [$I_D$], [$Delta_"rep" (theta_D) - Delta_"rep" (theta_S)$], [Does the training objective change the value of depth?],
    [$Delta_"recipe"^=$], [$mu(theta_D^"dep", 1) - mu(theta_S^"dep", "dup")$], [Deployment-selected recipes; equal calls per selected position],
    [$Delta_"recipe"$], [$mu(theta_D^"dep", 1) - mu(theta_S^"dep", 0)$], [Deployable recipes; compare actual total calls],
  ),
  caption: [Factorial and deployment-selected comparisons. Every row is a fixed linear combination of cell means.],
) <tab-contrasts>

The two interactions are the architecture-by-training effects. Written out,
$ I_S = [mu(theta_S, 1) - mu(theta_S, "dup")] - [mu(theta_0, 1) - mu(theta_0, "dup")], $ <eq-interaction>
and $I_D$ is the same expression with $(theta_D, theta_S)$ in place of $(theta_S, theta_0)$. Neither is identified by any comparison within one checkpoint.

#proposition(title: [Paired identification of contrasts])[
  Assume the conditions of @prop-split, with the selected checkpoints, gates and routing rule fixed before the test families are read. Let $c = sum_(k) lambda_k mu(k)$ be a contrast over cells $k$ with $sum_k lambda_k = 0$ and $Lambda = sum_k |lambda_k|$. For each test family define $D_f^c = n_f^(-1) sum_(i in f) sum_k lambda_k Y_i (k)$. Then conditional on the fitted objects, the $D_f^c$ are independent with mean $c$ and values in $[-Lambda\/2, Lambda\/2]$, and
  $ bb(P)(|overline(D)^c - c| >= t) <= 2 exp(-2 m t^2 \/ Lambda^2). $ <eq-hoeff-c>
  Main contrasts have $Lambda = 2$ and interactions $Lambda = 4$.
] <prop-ident>

#proof[
  By @prop-split, family-level outcomes of each cell are independent across test families with population means $mu(k)$; $D_f^c$ is a fixed linear combination of them, so the $D_f^c$ are independent with mean $c$. Since $Y_i (k) in {0, 1}$ and the weights sum to zero, $sum_k lambda_k Y_i (k)$ lies between minus and plus the sum of the positive weights, which is $Lambda \/ 2$; averaging over $i$ preserves the bounds. Hoeffding's inequality for variables with range $Lambda$ gives @eq-hoeff-c.
]

At $alpha = 0.05$ and $m = 400$ families the two-sided half-width is $0.1358$ for a main contrast and $0.2716$ for an interaction. Interactions cost about four times as many families as main effects for the same precision.

== What a fixed-checkpoint pilot can and cannot answer <sec-pilot>

The experiment of @sec-smallest runs only $theta_0$. It identifies $Delta_"dup" (theta_0)$ and $Delta_"rep" (theta_0)$ on $frak(F)$ and nothing else in @tab-contrasts. It cannot identify $Delta_"train"$, $I_S$, $Delta_"obj"$, $I_D$ or either recipe contrast, all of which need a conventionally trained checkpoint ($theta_S$ or $theta_S^"dep"$). Three consequences follow.

- A positive $Delta_"rep" (theta_0)$ does not show that the repeat is worth its inference cost. Conventional post-training might obtain the same gain with no added inference compute ($Delta_"train" >= Delta_"rep" (theta_0)$ is possible) and might absorb it ($I_S < 0$).
- A null $Delta_"rep" (theta_0)$ does not show that the repeat is useless. The output-fed input lies outside what $B_L$ saw in training at $theta_0$ (@lem-type), and a model trained with the repeat may need it ($Delta_"rep" (theta_D) > 0$).
- Any claim that depth-aware training beats ordinary fine-tuning requires the conventional baseline, trained from the same $theta_0$ under matched data and the declared compute convention.

== Training randomness

Conditional on the selected checkpoints, @prop-ident is exact. Training is itself random (seeds, data order). With one seed per recipe, conclusions concern those checkpoints. With $n_"seed"$ independent seeds per recipe, the seed is a second random factor crossed with families: per-seed contrasts share the same test families and are not independent across seeds. A valid interval for the seed-averaged population contrast needs a two-factor analysis that this paper does not develop; until one is predeclared, conclusions must be stated conditionally on the trained checkpoints.

== Fixed-position diagnosis versus free-running routing <sec-routing>

Two different position rules answer two different questions.

_Fixed-position diagnosis._ The document prefix is forced to gold up to the field, and $P$ consists of the field's value and delimiter positions as known from the gold serialisation. By @thm-field this measures the conditional effect of the repeat on the field-local event given a correct prefix. It uses gold information and is not deployable.

_Free-running routing._ A routing function $rho(sigma_t, s_t^((0))) in {0, 1}$ is computed from _permitted decision-time data_ only. These are the arm's own emitted tokens (for example a grammar state "inside a numeric table cell"), its own first-call scores at $t$ (the first call is always made, so its margin is available for free), its guard and auxiliary state, and the page image. Not permitted are adjudicated labels, outputs of other arms unless they are computed and charged within this arm, any statistic of test outcomes, the identity of a test family, and any parameter tuned on test data. An adaptive rule such as "repeat if the first-call margin is below $tau_"route"$" is permitted, and @thm-dup covers it.

_Matched policy comparison._ An adaptive rule spends extra calls where they seem needed. To separate _where_ computation is spent from _how much_ is spent, compare it with a budget-matched non-adaptive rule that repeats at numeric positions with a fixed probability $q$, randomised by a seed that depends only on the document and position (so that @thm-dup still applies to its duplicate). Choose $q$ on validation so that the expected number of repeats per document matches. Both rules are evaluated free-running on the same test families.

= Estimands, accounting and uncertainty <sec-inference>

== Outcomes and the exact-field change

For each assigned field and arm the outcome is one of: _correct posting_ (C), _wrong posting_ (X, which is critical because a wrong value enters the ledger silently), _abstention_ (A) and _failure_ (Fl, any failure code of @sec-reader). Ungated readers never abstain. The exactness indicator is $Y = bb(1)[O = "C"]$. Comparing a treatment T with a control C over all $N$ assigned fields, a _recovery_ is $Y^"C" = 0, Y^"T" = 1$ and a _regression_ is $Y^"C" = 1, Y^"T" = 0$. With $R$ recoveries and $G$ regressions,
$ hat(Delta) = (R - G) / N $ <eq-delta>
is the pooled exact-field change. Abstentions and failures stay in $N$. Coverage is the fraction of assigned fields posted, and the critical rate is the fraction posted wrong. Because a net change can hide churn, the full $4 times 4$ transition table is reported, including _new_ critical postings (transitions into X). A field can also change its emitted string without changing $Y$, for example from one wrong value to another; such changes are counted separately.

== Sampling model and estimands

Families are drawn independently from $frak(F)$. For deterministic arms on fixed checkpoints, a family's outcomes are deterministic functions of the family, so all randomness in the estimators comes from which families are sampled. Sampled family $j$ contributes its number of assigned fields $n_j$ and its difference
$ D_j = 1/n_j sum_(i in f_j) (Y_i^"T" - Y_i^"C") in [-1, 1], $ <eq-df>
and the pairs $(n_j, D_j)$ are independent and identically distributed. Three estimands must be kept apart:
$ Delta_"eq" &= bb(E)[D], quad Delta_"pool" = bb(E)[n D] \/ bb(E)[n], \
  Delta_w (n_1,dots,n_m) &= sum_j w_j mu_D (n_j), quad w_j = n_j \/ sum_k n_k. $ <eq-estimands>
where $mu_D (n) = bb(E)[D | n_f = n]$. The equal-family mean $overline(D) = m^(-1) sum_j D_j$ estimates $Delta_"eq"$. The pooled change @eq-delta equals $sum_j w_j D_j$; conditional on the sizes it is unbiased for the size-conditional target $Delta_w$, which is random because it depends on the sampled sizes, and, if $0<bb(E)[n]<infinity$, it is consistent by the law of large numbers for the population ratio $Delta_"pool"$. For example, let half of the families have one field with $mu_D (1) = 1\/2$ and half have nine with $mu_D (9) = -1\/2$. Then $Delta_"eq" = 0$ and $Delta_"pool" = -2\/5$, while with $m = 2$ the target $Delta_w$ is $1\/2$, $-2\/5$ or $-1\/2$ with expectation $-1\/5$. The estimand must be predeclared.

== Confidence statements

#proposition(title: [Hoeffding intervals at the family level])[
  + $bb(P)(|overline(D) - Delta_"eq"| >= t) <= 2 exp(-m t^2 \/ 2)$, so $overline(D) plus.minus t_alpha$ with $t_alpha = sqrt(2 ln(2\/alpha) \/ m)$ is a conservative $1 - alpha$ interval.
  + Conditional on the sizes, $bb(P)(|hat(Delta) - Delta_w| >= t | n_1, dots, n_m) <= 2 exp(-t^2 \/ (2 sum_j w_j^2))$, so unequal sizes act like $m_"eff" = 1 \/ sum_j w_j^2 <= m$ families.
  + If $1 <= n_f <= n_max$ almost surely, then with probability at least $1 - alpha$, $|hat(Delta) - Delta_"pool"| <= (2 n_max \/ overline(n)) sqrt(ln(2\/alpha) \/ (2 m))$, where $overline(n) = m^(-1) sum_j n_j$.
  Fields within a family may be arbitrarily dependent.
] <prop-hoeff>

#proof[
  Hoeffding's inequality @hoeffding1963 for independent $X_j in [a_j, b_j]$ states $bb(P)(sum_j (X_j - bb(E) X_j) >= s) <= exp(-2 s^2 \/ sum_j (b_j - a_j)^2)$; double it for two sides. (1) Take $X_j = D_j$ with range $2$ and $s = m t$. (2) Given the sizes, the $D_j$ are independent with $bb(E)[D_j | n_j] = mu_D (n_j)$ because the pairs are independent; take $X_j = w_j D_j$ with range $2 w_j$. By Cauchy–Schwarz, $sum_j w_j^2 >= 1\/m$. (3) $hat(Delta) - Delta_"pool" = (m^(-1) sum_j n_j (D_j - Delta_"pool")) \/ overline(n)$. The summands are independent, have mean $bb(E)[n D] - Delta_"pool" bb(E)[n] = 0$, and lie in $[-n_max (1+Delta_"pool"), n_max (1-Delta_"pool")]$ because $0<n_j<=n_max$ and $D_j in [-1,1]$. At each fixed population ratio this interval has width $2 n_max$. Applying Hoeffding to the numerator proves the stated ratio bound. Only independence across families is used.
]

The interval is conservative and wide. At $alpha = 0.05$ the half-width in part 1 is $1.3581$ for $m = 4$ (wider than the whole range, so it says nothing), $0.3507$ for $m = 60$ and $0.1358$ for $m = 400$. A half-width of $0.05$ needs $2952$ families, $0.02$ needs $18 thin 445$ and $0.01$ needs $73 thin 778$. Variance-adaptive intervals can be much narrower when discordance is rare, but they must be predeclared.

_Multiplicity._ For $k$ co-primary contrasts, simultaneous intervals use Bonferroni's correction (level $alpha\/k$ each): at $k = 4$ and $m = 400$ the half-width is $0.1593$, and a half-width of $0.05$ needs $4061$ families. Decisions of the form "contrast $j$ exceeds $delta_"min"$" are tests of $H_(0,j): Delta_j <= delta_"min"$. For a range-$Lambda$ contrast, $p_j = exp(-2 m (overline(D)_j - delta_"min")_+^2 \/ Lambda^2)$ is a valid one-sided $p$-value, because under $H_(0,j)$, $bb(P)(overline(D)_j - delta_"min" >= s) <= bb(P)(overline(D)_j - Delta_j >= s)$. Holm's step-down procedure @holm1979 applied to $p_1, dots, p_k$ controls the familywise error rate of these tests. It is a testing procedure and does not yield simultaneous intervals.

_Direction by the sign test._ When $n_f = 1$, $D_f in {-1, 0, 1}$ and $Delta_"eq" = bb(P)(D_f != 0)(2 rho.alt - 1)$, where $rho.alt = bb(P)(D_f = 1 | D_f != 0)$; so $Delta_"eq" > 0$ if and only if $rho.alt > 1\/2$. Given the number $n_"dis"$ of discordant families, the number $R_+$ of positive ones is binomial with parameters $(n_"dis", rho.alt)$, and under $rho.alt <= 1\/2$, $bb(P)(R_+ >= r) <= sum_(k >= r) binom(n_"dis", k) 2^(-n_"dis")$. The exact one-sided sign test is therefore a test of $Delta_"eq" <= 0$, and far more economical than Hoeffding's interval when discordance is rare. For example, $7$ positive of $8$ gives $9\/256$ and $3$ of $4$ gives $5\/16$. When $n_f > 1$ the sign test concerns the sign of the median discordant family, not the mean. If three quarters of discordant families have $D_f = 1\/10$ and one quarter have $D_f = -4\/5$, the mean is $-1\/8$, yet at $n_"dis" = 20$ the one-sided $5%$ test (critical value $15$) rejects in the positive direction with probability $0.6172$.

== Rare harms <sec-rare>

A decision rule must also bound harm, and harm is rare. Let $B_f = bb(1)["family" f "has at least one new critical posting"]$, and let $pi_"new" = bb(E)[B_f]$. The equal-family change in critical rate satisfies $Delta_"crit" <= bb(E)["fraction of new critical postings"] <= pi_"new"$, because repaired critical postings only lower it and a fraction is at most its indicator. The $B_f$ are independent Bernoulli variables, so the exact one-sided Clopper–Pearson upper bound applies @clopper1934. With no events among $m$ families it is $1 - alpha^(1\/m)$. Bounding $pi_"new" <= 0.001$ at one-sided $alpha = 0.05$ therefore needs $2995$ families without a new critical posting. Bounding the signed change in critical rate by Hoeffding's inequality instead would need $2 ln(1\/alpha) \/ 0.001^2 = 5 thin 991 thin 465$ families, which is why the rare-harm bound is stated on $pi_"new"$.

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

There are $R = 4$ recoveries (A$->$C, X$->$C twice, Fl$->$C) and $G = 2$ regressions (C$->$X, C$->$Fl), so $hat(Delta) = 2\/12 = 1\/6$, while $overline(D) = (1 + 1\/2 + 0 + 0)\/4 = 3\/8$. The weighting changes the answer by more than a factor of two. Exact postings rise from $6$ to $8$ and coverage from $8\/12$ to $10\/12$. Critical wrong postings stay at $2$, yet two old ones were repaired and two new ones were created (C$->$X and A$->$X), which a net count conceals; two of the four families have $B_f = 1$. The size weights are $(1\/12, 1\/6, 1\/4, 1\/2)$, so $sum w_f^2 = 25\/72$ and $m_"eff" = 72\/25 = 2.88$. With four families no interval is informative.

== Selected subsets cannot establish population efficacy <sec-selected>

If only fields satisfying a criterion $S$ are evaluated (stock wrong, stock margin below a threshold, an arithmetic conflict), the estimate targets $bb(E)[D | S]$, while the population change is
$ Delta = bb(P)(S) bb(E)[D | S] + bb(P)(not S) bb(E)[D | not S]. $ <eq-decomp>
If $S$ is "stock wrong", only recoveries are possible inside $S$ and every regression is excluded by construction. In autoregressive reading there is a second trap. A repeat applied inside $S$ changes the committed state and can alter _later_ fields outside $S$. In @sec-twofield the selected field has $D = 0$ and the untouched later field has $D = -1$. So $bb(E)[D | not S] = 0$ cannot be assumed even for fields where no repeat was applied. Population efficacy needs a random sample of all assigned fields with both arms run free.

_Post-selection._ Choosing among $M$ position rules or thresholds by test performance inflates the reported maximum. For paired differences with range $2$, a union bound gives $bb(P)(max_k |overline(D)_k - Delta_k| >= t) <= 2 M exp(-m t^2 \/ 2)$, so with $M = 10$ and $m = 200$ the optimism at level $0.05$ is up to $0.2448$, twice the figure of @eq-select for rates in $[0, 1]$. Selection belongs on validation families. If it must be made on test data, the level must be divided by $M$ and the selection reported.

= Costs, latency and a decision policy <sec-cost>

_Inference cost_, in device-independent units, is block evaluations per document ($L T_r$ for stock and $L T_r+n_(P,r)$ for duplicate or repeat, where $T_r$ and $n_(P,r)$ are the realized token count and selected-position count of arm $r$; report each arm’s own counts), plus bytes of private branch state per selected position. _Latency_ is wall-clock time per page measured prospectively on declared hardware and software, with median and 95th percentile and warm and cold starts reported separately. _Training cost_ is token positions processed times forward and backward block evaluations (about $3 |P_"tr" (D)|$ extra final-block forward-equivalents per document for the depth-aware recipe), with accelerator hours and peak memory measured prospectively, since the serial chain of @sec-train changes both. Training cost is paid once and amortised over deployment volume; inference cost recurs on every page. This paper reports no latency or quality observation.

A decision rule must weigh conditional benefits against latency and critical postings. A hypothetical rule, whose numbers are placeholders to be fixed before data, adopts a treatment for population $frak(F)$ only if all of the following hold.

- (D1) Holm's procedure, applied to the co-primary contrasts, rejects $H_0: Delta_"eq" <= delta_"min"$ for the treatment at familywise level $alpha$ (for example $delta_"min" = 0.02$ exact fields per assigned field).
- (D2) The exact upper confidence bound on $pi_"new"$ is at most $kappa_"max"$ (for example $0.001$).
- (D3) The added inference cost is at most $c_"max"$ block evaluations per page, and the measured 95th-percentile added latency is at most $ell_"max"$ seconds per page.
- (D4) Stock–duplicate parity holds on every test document.

A single utility $U = Delta_"eq" - Lambda_X Delta_"crit" - Lambda_L Delta_"latency"$ with declared exchange rates $Lambda_X$ and $Lambda_L$ is an alternative. Under Hoeffding's inequality, resolving $delta_"min" = 0.02$ needs about eighteen thousand families, and (D2) needs about three thousand families without a new critical posting. These numbers are themselves a finding about what such a study can afford to claim.

_Falsifiers._ Each is evaluated by the predeclared rule at level $alpha$; a point estimate alone falsifies nothing.

- (F1) Any stock–duplicate content mismatch refutes the implementation premises (@cor-dup); no efficacy statement may be made from that run.
- (F2) At $theta_0$, for population $frak(F)$ and the declared rule, the hypothesis $Delta_"rep" (theta_0) >= delta_"min"$ is refuted if the one-sided upper confidence bound for $Delta_"rep" (theta_0)$ lies below $delta_"min"$. The hypothesis that the repeat does no harm is refuted if the one-sided sign test ($n_f = 1$) rejects in the harmful direction, or if the exact lower confidence bound on $pi_"new"$ for the repeat exceeds $kappa_"max"$.
- (F3) The hypothesis that depth-aware training beats conventional post-training at equal inference calls is refuted if the upper bound on $Delta_"recipe"^=$ lies below $delta_"min"$ under the primary matching convention. A hypothesised interaction ($I_S > 0$ or $I_D > 0$) is refuted if its upper bound lies below $0$.
- (F4) A treatment fails (D3) on measured latency regardless of quality.

A non-positive point estimate is not a refutation. With $m = 100$ families, $10%$ discordance and recoveries making up a share $rho.alt$ of discordant families, the probability that $R <= G$ is $0.3173$ when $rho.alt = 0.6$ (so $Delta = +0.02$), $0.2122$ when $rho.alt = 0.65$, $0.1291$ when $rho.alt = 0.7$ and $0.0331$ when $rho.alt = 0.8$ (so $Delta = +0.06$).

= What earlier project records do and do not show <sec-evidence>

Three earlier records bear on this paper. None measures the effect of either factor.

_A field that was already correct._ The recorded field of @rem-f07 is a unit price on a synthetic development document that had been seen before, identified in an earlier one-field feasibility study. In a later stock-only verification, the five score triples at its predicted positions were compared with the recorded output and matched; the margins quoted above come from that comparison. The verification's stricter runtime-and-capture qualification was not met: no public pair and none of the five capture rows qualified, because the recorded launcher argument vector differed literally from the frozen contract. The margins are therefore accepted observations of score values, not qualified native captures. The stock reading was exact, so the field contributes zero eligible recoveries. No duplicate, repeat or private-branch evaluation was executed for it; the number of measured extra native passes is zero. The earlier stock observations did not capture the complete native per-position state that a private replay requires. A single exposed development field cannot estimate any population quantity.

_Mapping is not reading._ One controlled three-family study of a structured-extraction pipeline compared two frozen mapping algorithms on the same native reader output, across four variants with 23 assigned field slots each (92 in all). On the variant with unfamiliar label wording both mappers scored $0\/23$ fields and $0\/43$ table cells, although every expected value was present in the reader's raw output. Over all four variants the older mapper matched $42\/92$ field slots and the newer one $69\/92$ (27 gains, no losses), with equal-family means of $0.50$ and $0.75$. These are extraction-and-mapping scores, not character-recognition accuracy. A field can fail downstream of reading, and neither post-training the reader nor repeating its final block can repair such a failure. A study of the reading factors must hold the mapping fixed across arms or score reading separately. The pooled $42\/92 approx 0.457$ against the equal-family $0.50$ is another instance of the weighting effect.

_Runtime provenance only._ Recent CPU-only work established limited provenance of the runtime (interpreter and launcher identity, environment values) and recorded a literal mismatch in one environment value. It involved no recognition, no model output and no observation of efficacy, latency or quality.

The cited literature has its own limits. TrOCR's results concern supervised training of a different architecture on public benchmarks @li2023trocr. Geiping et al. @geiping2025recurrent trained recurrence into a language model from the start. Neither is evidence about one retrofitted repeat in a stock document reader.

= The smallest discriminating experiment <sec-smallest>

The cheapest observation that separates "a frozen-checkpoint repeat changes exact fields in a net positive direction on this population" from "it changes nothing" and from "it does harm" is the following. It does not test training. @sec-pilot lists what it cannot answer; the factorial of @sec-design is the subsequent step, justified only by a positive result here.

_Population and sample._ Declare $frak(F)$ and draw $m$ families from material never exposed to any author. In each family, select one assigned numeric field by a predeclared random rule before any arm runs, so that $n_f = 1$, the equal-family and pooled estimands coincide, and the sign test is a test of the mean.

_Arms._ Frozen checkpoint $theta_0$, with stock, duplicate ($b^* = 1$) and repeat. The position rule is free-running: every position whose grammar state is "inside a numeric cell", including the tokens of its closing delimiter. Decoding is whole-document and free-running, and every failure is counted.

_Step 1, parity._ Compare the complete emitted sequences of stock and duplicate, and their committed final-block entries at selected positions, byte for byte on all $m$ families. Any mismatch stops the experiment (F1).

_Step 2, outcomes._ For stock and repeat, record ungated exactness of the sampled field, the transition table, $R$, $G$, the number $n_"dis" = R + G$ of discordant families, the number of fields whose emitted string changed without a change in correctness, the posting outcomes at a predeclared gate $tau$, and new critical postings.

_Step 3, the predeclared decision rule_ (one-sided level $alpha = 0.05$).
- Direction: the exact sign test of $rho.alt <= 1\/2$ on the $n_"dis"$ discordant families, which here tests $Delta_"rep" (theta_0) <= 0$.
- Magnitude: $(R - G)\/m$ with its two-sided Hoeffding interval.
- Harm: the exact upper bound on $pi_"new"$ for the repeat, and the sign test in the harmful direction.
- Cost: physical calls counted exactly, and latency measured if the run is timed on declared hardware.

_Planning (hypothetical)._ If $10%$ of families are discordant and $80%$ of discordant families are recoveries, the test rejects with probability $0.48$ at $m = 100$ and $0.83$ at $m = 200$. If recoveries and regressions are equally likely, it rejects with probability $0.023$ at $m = 100$, within its level. These are planning calculations, not predictions.

_Readings of the outcome._
- _Parity failure._ An implementation or determinism defect; no efficacy statement may be made.
- _$n_"dis" = 0$._ No sampled field changed correctness. Emitted strings may still have changed (from one wrong value to another, or between posting and abstaining) and are reported separately. With confidence $1 - alpha$, $bb(P)(D_f != 0) <= 1 - alpha^(1\/m)$, hence $|Delta_"rep" (theta_0)| <= 1 - alpha^(1\/m)$, which is $0.0295$ at $m = 100$.
- _The sign test rejects and the harm bound is within $kappa_"max"$._ Evidence of a positive frozen-checkpoint effect on this population and rule. It justifies the training factorial, not deployment.
- _The sign test does not reject._ No positive evidence. This is not a refutation of a positive effect: even $R <= G$ occurs with probability $0.3173$ when $Delta = +0.02$ at $m = 100$. A benefit of at least $delta_"min"$ is refuted only when the upper confidence bound lies below $delta_"min"$ (F2).
- _Harm._ A significant excess of regressions in the prespecified harmful direction supports a negative exactness effect. A lower bound above the critical-harm tolerance supports excess critical risk. An upper bound above that tolerance alone leaves safety uncertified.

#v(1em)
#block(inset: (x: 0em))[
  #set text(size: 9.5pt)
  #strong[Note on sources.] The manuscript base was #link("https://github.com/jackgumpe/eledgercare/commit/ab87698f28960454c15622015d300e9cb69dc135")[ab87698f28960454c15622015d300e9cb69dc135], and the manuscript assignment was #link("https://github.com/jackgumpe/eledgercare/commit/b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2")[b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2]. The coordinator edited the typesetting and clarified the harm decision and the scope of the fixed-parameter weighting identity. The project records consulted were a controlled structured-coverage diagnosis (17 November 2026), a one-field feasibility study (26 November 2026), a stock-only score verification (27 November 2026) and a runtime-provenance record (3 December 2026); they were read, not rerun. Every constructed number is reproduced by the accompanying script `finite-checks.py` in exact rational arithmetic, using only the Python standard library. No model, OCR engine, accelerator or document was executed for this paper, and none of its examples is a measurement. An earlier internal edition treated related mechanisms; it is an antecedent only, and no argument here depends on it.
]

#set text(size: 10pt)
#bibliography("refs.bib", title: [References], style: "ieee")
