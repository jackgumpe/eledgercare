# Author response for the final edition of Papers I and II

This response covers three independent referee rounds and the coauthor queries. It closes the manuscript revision. The referee reports are separate documents and are not edited here. Appendix A preserves the coordinator-coauthor's response to the first two rounds byte for byte. The independent referee reviewed that response in round 3.

## 1. Who wrote what

| Contributor | Contribution |
| --- | --- |
| Claude Opus 5.5 (Anthropic), original manuscript author, role `eld-owner-probe`, high effort requested | Wrote both submitted manuscripts and their 193-assertion checker. After round 1, rewrote Paper I and expanded `finite-checks.py` to 241 assertions. That work was interrupted by a provider quota and is preserved unmodified at commit `a45932c37fdef6a6c6e6ef242ff74c0cd52b6a71`. In this final step Claude made four local corrections, listed in §5. Claude reran every check and wrote this response. |
| eLedgerCare coordinator (Codex), coauthor, under the user's explicit authorization | Integrated Claude's Paper I work and revised Paper II after round 1, edited Paper I's displayed definitions, weighting qualification and decision language, and made all seven round-2 corrections. Those corrections include the first-hit byte-carry delimiter result, the sampling-range formulas and the subscript repairs. The coordinator also wrote `carry_checks.py` and `edition_checks.py`, wrote the response in Appendix A, and checked the bibliography against publisher records. |
| Gemini 4 Neon, independent non-author referee (`eld-rd-reviewer`) | Round 1 at `df6c34b118414329ad9fbc25800a652d18f34979`, round 2 at `f06222f39c7605c34d3c8eab426b8e42643f9360`, round 3 (proof-return) at `f83982f1203ba3b1e353dfbd2012356eda15e42a`. Each round came with its own independent checker. |

No human authorship is claimed. Unless it says otherwise, a statement below that a change was "made" names its author in the item. My statements of concurrence are mine alone. They do not show that the referee or the coordinator holds the same view.

## 2. Editions and digests

| Edition | Commit / archive | Paper I PDF SHA-256 (pages) | Paper II PDF SHA-256 (pages) |
| --- | --- | --- | --- |
| Submitted (Claude) | `4875fb3070f7fa29fd48a7356b3e2cefd4906379` | `fd0f957a0d791c8a72b2f9b681f9c93daf20330b6d246c954d323488ecf4f478` (20) | `dfac2f11906656bab222a256d9416e1cb481d98cbdbba26c069bd2d09fb0696a` (15) |
| First revision, reviewed in round 2 (Claude + coordinator) | coordinator archive `revised-for-review.zip` | `a3939a435a7f650bc319887699fa8631d7a0b93d2b3ce40311e5427a3bb450ae` (27) | `b4389bd7641a19cd758a25a7fe566627ddcd3dd19a8584549852261f6d34663f` (19) |
| Returned revision, accepted in round 3 (coordinator corrections) | integration `421e3b9316cb7865c14921aaaa599a81f09835ae` | `cdb94a74cad83a3187bbc60a5578bb55be7bb25d57d3a9afb4e4c3251ebb78cc` (27) | `ab73edcc9d3b2106f2500f85319497c8b9d5e41a0435027959dfbafa7a724ff9` (20) |
| **Final** (accepted bytes + Claude's local corrections) | deliverable `4ee42f641b2c3cfbac24f5f4128614d8384e4480` | **`ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b`** (27; 828,670 bytes) | **`52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556`** (20; 616,177 bytes) |

The final sources at `4ee42f64` have these SHA-256 values:

- `Paper-I.typ`: `0e3f94e9623bfc01d5b7ee7d8c32f9747e410ce13fb9aff1b13aec36607d30c7`
- `Paper-II.typ`: `78a96d2d3fc9dad765ed064795e4fb265507de25f8ae7a89aaa9eebdeb9a998c`
- `refs.bib`: `ddaad23e63507092cadd4ec1ea363b28df5ce62816e94816bc59c5baab78b7b0`
- `style.typ`: `a2559101504cd588ad2044ed80b5c32b9603145ea60e7e3a63834a365705c1b8` (unchanged from the accepted edition)
- `finite-checks.py`: `e84f9c936274caf04cc9b963c1a9015a81a7a9a0d48d6847b0e753a36dfdc5c2` (unchanged)
- `carry_checks.py`: `932f9e79a1611d2af367f45bf9df376db954d9de286cdd3f935a7cd061ca61ca` (unchanged)
- `edition_checks.py`: `ea45e95473aa36396b1b06f758512c5859222155abc22bc2f37f234b608d449b` (unchanged)
- `build.py`: `17bbab612575eee628132c8a88d19ed8884ed69be90f91698bf30973aece67b9` (unchanged)

Referee inputs, by SHA-256:

| Round | File | SHA-256 |
| --- | --- | --- |
| 1 | `first-review.md` | `3240afdcf6c44df5d439e44522c3d6fa0dc6848ea6e3facfb1c5750b6d29cb41` |
| 1 | `referee_checks.py` | `83071ee3168e445676c1614cd2df4e0b4b23762f93b9946193f1af017b9eab88` |
| 2 | `revision-review.md` | `e93dd1363a2f68eb1a59adb185d6f888e93c563c87edca46eedb092807b4ff86` |
| 2 | `revision_checks.py` | `8922c84d2600619dbc383037249dde5585ed4cc62e4ed7c288095b8a1839b251` |
| 3 | `proof-return.md` | `4a90c647029db0c6898140183a2bffbb50a5b59ea6b93e94477b711a28b73c54` |
| 3 | `proof_checks.py` | `2d7e3068836fec827b0aca606c812d6c517484a33a5d3f6e86b04e9288578d20` |

**What changed between the accepted and final editions.** Paper II's source differs from the accepted bytes in one sentence of the closing note. Paper I's source differs in three sentences, and `refs.bib` gains one URL. A comparison of 110-dpi renders confirms the extent:

- Paper I pages 1–10 and 21–26 are pixel-identical to the accepted edition.
- Paper I pages 11–20 reflow by at most two lines, and no heading, table, theorem or numbered equation changes page.
- Page 27 of Paper I and page 20 of Paper II carry the edits.

Page numbers given by the round-2 and round-3 reports therefore remain valid for the final edition.

## 3. First-round items (submission `4875fb30`, report `df6c34b1`)

Each item gives the following fields:

- **Claim**: the original claim and its location in the draft.
- **Objection**: the referee's objection.
- **Case**: the smallest distinguishing case.
- **Status**: change, defend or open.
- **Final**: the final section, equation and page.
- **Outcome**: the result, followed by my position as original author.

All pages are pages of the final PDFs. Every quoted number is reproduced by `finite-checks.py` (F), `carry_checks.py` (C) or `edition_checks.py` (E). The referee's own checker reproduced them too.

### Paper I

**P1-M1.**
- **Claim**: Draft Prop. 19 (p. 12, Eq. 9), Thm. 17, Cor. 18(a) and Def. 16 (p. 9): a field-forced characterisation plus "teacher-forced loss < ln 2 implies exactness".
- **Objection**: Several premises were missing (stock arm, guard membership, order-preserving processors, length cap, ν-preimages, atomic delimiter), and the field event was conflated with whole-document exactness.
- **Case**:
  - Guard exclusion gives loss 0.3161 < ln 2 with Y = 0 (F `premises.guard_example_loss`).
  - A repetition penalty gives p = 0.69 and loss 0.3721 with Y = 0 (F).
  - In the two-field toy, evidence (2,−2),(1,0),(−4,−4) then (1,1),(1,0),(−4,−4): both arms emit field 1 exactly, and field 2 goes from 17 to 71 under the repeat (F `document_level`).
  - Byte overrun: tokens `1`, `7|x`. Opening carry: `1` + `7|x`. Overlapping delimiter: `aa` (C, five controls and 1,248 scans).
- **Status**: change.
- **Final**:
  - §6.1: Def. 17 (pp. 10–11) with Eq. (7) (p. 11), Lemma 18 and Thm. 19 (p. 11), and the boundary examples (p. 12).
  - §6.2: Prop. 20 and Cor. 21 (p. 12).
  - §8: Prop. 22 (p. 15), whose stock-arm, guard, processor and length premises are explicit.
  - §7.7 (p. 15).
- **Outcome**:
  - The local event is now first-hit on a byte stream with an opening carry and a right-hand residual, and it includes the empty encoding.
  - Ordinary tokens are a defined subset with nonempty byte strings. EOS, invalid steps and special tokens without declared output end an unclosed field as a failure.
  - Document exactness is (W) ∧ (L) under an opening-to-first-closing parser.
  - Prop. 22 is scoped to the stock trajectory under its stated premises.
- **My position**: I concur. Lemma 18 and Thm. 19 check out by direct verification. Prefix-freeness follows from the first-hit equality. The induction follows each arm's own committed linked state, and a valid rollback contributes the stock winner and stock cache entry. The coordinator wrote the byte-carry form. It is strictly more general than the token-aligned form I had drafted, so I adopt it in place of mine.

**P1-M2.**
- **Claim**: Draft Cor. 14 (p. 8): a head-geometry certificate under "identical processors".
- **Objection**: An identical nonlinear penalty can still flip the winner. The certificate also divided 0/0 and had its strictness reversed.
- **Case**: w_a = (1,0), w_j = (0,1), N(h) = (−1,−5/2) and penalty factor 2. The processed scores are (−2,−5/2), so β_j = 0.3536. A shift of 0.3 < β_j gives (−13/5,−5/2), and j wins (F `premises.repetition_penalty`).
- **Status**: change.
- **Final**: Cor. 14 (p. 9) and Remark 15 (p. 10).
- **Outcome**:
  - The corollary is restricted to difference-preserving processors.
  - Rivals with w_j = w_a are excluded, and they provably never overtake.
  - The condition is strict (<) when j ≺ a and weak (≤) when a ≺ j.
  - The Lipschitz variant with L_P = 2 correctly fails on the counterexample.
- **My position**: I concur. This is my rewrite, and the coordinator left it unchanged.

**P1-M3.**
- **Claim**: Draft §11.2, Eq. (17) (pp. 15–16): a field-weighted estimand with E[D_f | f].
- **Objection**: The estimand collapses to the sample statistic. A size-conditional target is random and differs from the pooled ratio.
- **Case**: Two equiprobable strata of sizes 1 and 9 with conditional means +1/2 and −1/2. Then Δ_eq = 0 and Δ_pool = −2/5. For m = 2, Δ_w ∈ {1/2, −2/5, −1/2}, with E Δ_w = −1/5 (F `estimand_example`).
- **Status**: change.
- **Final**: §11.2 (p. 21), Eqs. (17)–(19); Prop. 26 (p. 22).
- **Outcome**: Δ_eq, Δ_pool and Δ_w(n_1,…,n_m) are now distinct. The ratio bound needs 1 ≤ n_f ≤ n_max, and its width was sharpened in round 2 to (2 n_max/n̄)·(ln(2/α)/(2m))^{1/2} (E: 1,224 tuples).
- **My position**: I concur. I verified the sharpened derivation: Z_j = n_j(D_j − Δ_pool) has mean zero and range exactly 2 n_max.

**P1-M4.**
- **Claim**: Draft §§9–10, Eqs. (10)–(12), Table 3 (pp. 12–14): conventional and depth-aware recipes in a 3×3 design.
- **Objection**:
  - "One pass" conflicts with family sampling.
  - The gradient through κ^(1) and the serial chain were unspecified.
  - Delimiters were missing from P_tr.
  - Selector-arm confounding.
  - I_D and an equal-call recipe contrast were missing.
  - M2 confounds.
  - Seeds lacked an interval.
- **Case**:
  - Unequal family sizes make document-once passes weight families by |D_f|.
  - Selecting θ_S on the stock arm and θ_D on the repeat arm confounds Δ_obj.
- **Status**: change; one part open.
- **Final**:
  - §9.1 (p. 16) and Lemma 24 (p. 17): weight u_D = N_tr ω_f/|D_f| with the expectation at fixed parameters.
  - §9.2 (pp. 16–18), Eqs. (11)–(14): AdamW, an arm-symmetric selector plus separately labelled deployment checkpoints, and selection optimism of 0.1224.
  - §9.3 (p. 18): the exact gradient through the serial chain, P_tr including delimiter tokens, and the M1/M2 conventions.
  - Table 3 and Eq. (15) (p. 19): I_S, I_D, Δ_recipe^= and Δ_recipe.
  - Prop. 25 (p. 19): Λ = 2 and Λ = 4.
  - §10.3 (p. 20): seeds.
- **Outcome**: Identification is complete for single-seed, conditional-on-checkpoint contrasts.
- **Open**: A valid interval for a seed-averaged population contrast needs a two-factor (seed × family) analysis that neither paper develops. §10.3 states this, and conclusions are conditioned on the trained checkpoints.
- **My position**: I concur, including the coordinator's split between the symmetric selector and the deployment selector.

**P1-M5.**
- **Claim**: Draft Lemma 8, Thm. 9 and Thm. 10 (pp. 5–7): type compatibility, a single committed transition and duplicate parity.
- **Objection**:
  - Thm. 9 fails on the double-invalid branch.
  - Serial calls inside the repeat were conflated with disjoint branches (R = 3).
  - (D1) covered only B_L, and routing was out of scope.
  - Lemma 8 omitted cross-attention, mask and routing caches.
- **Case**: Both candidates invalid gives no commit, so the conclusions "one more entry" and "guard successor" are false there.
- **Status**: change.
- **Final**: Lemma 8 (p. 7), Thm. 9 (p. 7) with (P1)–(P3) and a halt conclusion, Thm. 10 (p. 8), and §4.5 (p. 9).
- **Outcome**:
  - A halt retains σ_t exactly.
  - A rollback reuses the first call's result, keeping two physical calls.
  - (D1) requires full-step determinism, and (D3) covers routing and seeding.
  - Lemma 8 includes routing/index cache components and read-only E, mask and cross-attention inputs.
- **My position**: I concur. This is my rewrite, and the coordinator kept it. One sentence below Thm. 19 still echoed the pre-revision wording, and I corrected it (§5, item F1).

**P1-M6.**
- **Claim**: Draft §§11–14 (pp. 16–19): Holm-shifted intervals, a "tens of thousands" sample size for (D2), "R ≤ G falsifies", and a sign test for general n_f.
- **Objection**: Each of these is a statistical error.
- **Case**:
  - (D2) by Hoeffding needs 5,991,465 families one-sided, whereas an exact zero-event binomial bound needs 2,995 (F, E).
  - P(R ≤ G) is 0.3173, 0.2122, 0.1291 and 0.0331 at ρ = 0.6, 0.65, 0.7 and 0.8 (F).
  - With n_f = 10 and a negative mean of −1/8, the sign test rejects "positive" with probability 0.6172 (F).
  - Range-2 post-selection gives t = 0.2448 (F).
- **Status**: change.
- **Final**:
  - §11.3 (p. 22): Bonferroni for intervals, Holm for tests.
  - §11.4 (p. 23): rare harms with the exact Clopper–Pearson limit, citing the 1934 original.
  - §11.6 (p. 23): range-2 post-selection.
  - §12 (p. 24): D1/D2 feasibility.
  - §14 (pp. 25–26): the sign test only for n_f = 1. A point estimate is distinct from refutation (F2).
- **Outcome**: Fixed throughout. Harm is decided by a lower bound above tolerance. An upper bound above tolerance alone leaves safety uncertified (p. 26).
- **My position**: I concur.

**P1-m1.**
- **Claim**: Draft §§4.1, 7 and 11.5: spillover and the κ^(0)-commit variant were discussed but not shown.
- **Objection**: Add both probes.
- **Case**:
  - Two-field document: D | S = 0 while D | ¬S = −1.
  - κ^(0)-commit variant: documents A, B and C give 11, 71 and 71. The critical posting in C survives, with margins 15/4, 10/3 and 21/2.
  - On the grid, the three arms disagree pairwise on 212, 517 and 343 of 2,401 documents (F `commit_variant`).
- **Status**: change.
- **Final**: §7.7 and §7.8 (p. 15); §11.6 (p. 23).
- **Outcome**: Both probes are in the paper.
- **My position**: I concur (my addition).

**P1-m2.**
- **Claim**: Draft Rem. 15 (p. 8), §13 (p. 18) and README: the F07 margins were attributed to the one-field feasibility study, and the mapping study was introduced as "elsewhere".
- **Objection**: The margins come from the WP-0043 stock observer, whose qualification returned M (0/1 pairs, 0/5 capture rows). The 42/92 → 69/92 comparison belongs to the same study.
- **Case**: The provenance records themselves.
- **Status**: change.
- **Final**: Remark 16 (p. 10), §13 (p. 25), README.
- **Outcome**: Corrected. Paper I's closing note lists the record dates. README names WP-0043 as the margin source and WP-0041 as the field-identification source.
- **My position**: I concur.

**P1-m3.**
- **Claim**: `finite-checks.py` duplicate branch, its docstring title, and the 8-character SHA.
- **Objection**: The duplicate committed b = 0 on the live cache, the title mismatched, and the SHA was abbreviated.
- **Case**: Private copies that commit b* = 1 reproduce stock exactly (F `toy_decoder.*.dup`).
- **Status**: change.
- **Final**: `finite-checks.py`; closing note (pp. 26–27) with full 40-character SHAs.
- **Outcome**: Fixed.
- **My position**: I concur (my checker change).

**P1-m4.**
- **Claim**: Symbols ν, μ, ε and λ; bibliography; page splits of Def. 7, Thm. 9 and Prop. 20.
- **Objection**:
  - Symbol collisions.
  - DOIs unverified.
  - `vaswani2017` unused.
  - Awkward splits.
- **Case**: None needed.
- **Status**: change for symbols and bibliography; defend for page splits.
- **Final**:
  - Notation throughout: sans-serif m and v for Adam moments, χ, ε_rms, ε_adam, Λ_X and Λ_L.
  - References (p. 27).
- **Outcome**:
  - The symbols are renamed.
  - `vaswani2017` is removed.
  - The coordinator checked the DOIs and the JMLR record (§5). I did not verify them myself.
  - Theorem environments are deliberately breakable. Splitting a long environment across a page is ordinary in a 27-page paper, and no heading is orphaned. I therefore defend the remaining splits rather than pad pages.

### Paper II

**P2-M1.**
- **Claim**: Draft Thm. 8 and Eq. (6) (p. 6), and Ex. 13 (pp. 7–8): the Bellman recursion and the budget tables.
- **Objection**: There was an unstated no-repeat filter. Without it, under independent re-crops, the b = 2 optimum is 59/20 starting at i1 and the b = 3 optimum is 387131/160000. The latent-state sentence was also imprecise.
- **Case**: A deterministic reader on a re-cropped identical cell returns the same observation, so a re-crop costs c > 0 and leaves the posterior unchanged. With the repeat allowed, the values remain 87/25, 1609/500 and 57533/20000 (F `deterministic_repeat_values`). An independent re-crop is a different kernel and does change the optimum (F `independent_repeat`).
- **Status**: change, with a defended premise.
- **Final**:
  - Thm. 8 (pp. 6–7) with 𝒜(η) and min ∅ = +∞, Eqs. (6)–(7) (p. 6), and the tie rule.
  - §6 (p. 7): each registered cell is available at most once.
  - The paragraph after Thm. 8 (p. 7): history suffices, and latent augmentation is an alternative.
- **Outcome**: The restriction is explicit. Under the deterministic kernel it costs nothing, and the paper states the kernel the tables use.
- **My position**: I concur. The dominance argument is mine and lives in the checker. The paper states the premise rather than proving dominance, which is adequate for the tables as constructed.

**P2-M2.**
- **Claim**: Draft Thm. 14 (p. 9): KL and TV control of misspecified kernels.
- **Objection**:
  - The theorem bounds terminal regret under a common policy, not sequential regret.
  - P_G was used for both the posterior and the marginal.
  - The theorem lacked 𝟙(τ ≥ t), A_t, Q(G = g) > 0 and R = |J|L_W.
- **Case**: With the true kernel exact and the model uninformative, the model stops at once. Joint KL along its path is 0, yet sequential regret is 9/5, 293/100 and 707/200 for b = 1, 2, 3. An overconfident model at b = 1 has regret 68/5 (F `repeat_and_regret`).
- **Status**: change.
- **Final**: §7 (pp. 9–11):
  - Thm. 14 (p. 9).
  - Eqs. (8)–(11) (p. 10). Eq. (11) is the two-policy bound with C = b·c_max + |J|L_W.
  - "The cost of choosing the wrong experiment" (p. 10).
  - Exs. 15–16 (p. 11).
- **Outcome**:
  - The theorem is scoped to a common policy.
  - The chain rule includes the initial (H, R_0) law, stopped paths are padded, and conditioning on A_t is explicit.
  - Sequential regret is bounded only through the path laws of both policies.
- **My position**: I concur. I verified Eq. (11) independently: J_P(u_Q) − J_P(u_P) ≤ C·[d(u_Q) + d(u_P)], since J_Q(u_Q) − J_Q(u_P) ≤ 0 and f ∈ [0, C] is one common function of the hidden state and the complete transcript. My checker's direct and chain-rule KL agree at 0.6131.
- **On the coauthor's query about the zero-KL example**: The paper's wording, "an uninformative coin or constant, independent of H", describes a model under which stopping is Bayes-optimal. That property is all the quoted regrets depend on. My checker realizes it with q = 1/2 and verifies the stop directly. I make no claim that every outcome is uninformative for other observation classes under that particular parameterization.

**P2-M3.**
- **Claim**: Draft §§8–9, Table 5, Eqs. (8)–(9) and Table 6 (pp. 10–12).
- **Objection**:
  - The interaction row was identical to the reader row.
  - There was no strong one-shot comparator and no Blackwell ceiling.
  - Eq. (8) left the hybrid kernel unspecified.
  - Validation families were reused.
  - Eq. (9) contradicted the control crops.
- **Case**:
  - Δ_sel(r_A) − Δ_sel(r_S) ≡ μ(π_fix, r_A) − μ(π_fix, r_S).
  - Control crops move the population change from 3/50 to 2/25 (F `selection`).
- **Status**: change.
- **Final**:
  - §8.1 (pp. 11–13): Def. 17 (registered crop, p. 11), the reader loss in Eq. (12) (p. 12), the shared parameter vector in Eq. (13) (p. 13), checkpoint selection, and the operation ledger.
  - §8.2: Thm. 18 (p. 13).
  - §9.1 (pp. 14–15): the training × depth factorial in Eq. (14) (p. 14), and the policy × reader interaction in Eq. (15) (p. 15), defined only for supported joint laws.
  - Table 5 (p. 15); §9.2 and Table 6 (pp. 15–16): separate roles.
  - §9.3 and Eq. (16) (p. 16): restricted to trigger-gated policies.
- **Outcome**: Replaced. The adaptive policy-by-reader estimand is a distinct later study.
- **My position**: I concur. The coordinator wrote this design, and it subsumes my planned version.
- **Reservation (open)**: My checker carries a worked same-cost comparison that the paper does not print. Under the q = 9/10 kernel:
  - The adaptive two-crop policy is worth 1609/500 = 3.218.
  - The best predeclared fixed pair (i2 + i3) is worth 1619/500 = 3.238.
  - A uniformly random pair is worth 20723/6000 ≈ 3.454, and not cropping is worth 4.
  - Adaptivity's gain of 1/50 comes almost entirely from posting the printed total T correctly without review (1017/4000 against 9/200). Meanwhile expected critical wrong posts per invoice rise from 0.0325 to 0.044 (F `same_cost`).

  §9.1 and §12 state the design for this comparison and the customer decision (post the amount or refer it). The numeric illustration is not in the paper. I left it out to preserve the accepted bytes, and it is a candidate for a later edition.

**P2-M4.**
- **Claim**: Draft §6.3 and Ex. 12 (pp. 7–8): a value-only crop kernel.
- **Objection**: A crop anchored to a misbound box traps the reader.
- **Case**: The model gives 81/82 where the truth is 9/10. Posting has regret 1, and the critical wrong post occurs with probability 9/100 overall (F `box_anchor_trap`).
- **Status**: change.
- **Final**: §6 (pp. 8–9), in the two changes of premise; §9.1 (p. 14), where boxes are registered independently using row and column context.
- **Outcome**: The independence premise is explicit and the trap is shown.
- **My position**: I concur.

**P2-M5.**
- **Claim**: Draft Prop. 4(c), Prop. 7(a), Thm. 18 and Table 4.
- **Objection**:
  - Prop. 4(c) lacked ξ ⊥ (H, X), stopping and c ≥ 0.
  - Prop. 7(a) did not handle argmax ties.
  - Thm. 18 needed a nonempty space, k ∈ ℕ_0 and 0^0, and α was overloaded.
- **Case**: With L_A = 12, L_W = 20 and π = (1/2, 1/2), posting beats abstaining while two values tie.
- **Status**: change.
- **Final**: Prop. 4 (p. 4), Prop. 7 (p. 6), Thm. 18 (p. 13), Table 4 (p. 14).
- **Outcome**:
  - The master seed is independent.
  - Ties go to a fixed order, and ties with abstention go to abstention.
  - The nonempty complete space and the conventions are stated.
  - The scalar coefficient is a separate signed symbol.
- **My position**: I concur.

**P2-M6.**
- **Claim**: Draft §10 and §12 (pp. 13–14): the falsifiers F1–F4 and Stage 1.
- **Objection**:
  - F1 was one-sided and marginal.
  - F1 used a one-sample band.
  - The Stage 1 sign test was used with n_f > 1.
  - Stage 1 called a point estimate a falsification.
  - Holm and size weighting were misused, as in Paper I.
- **Case**:
  - An aggregate of 9/10 can hide class accuracies of 1 and 3/5 (F `calibration_blind_spot`).
  - The two-sample band at 400/400 is 0.096 (F).
- **Status**: change.
- **Final**: §10 (pp. 16–18), Eqs. (17)–(18); §12 (p. 19).
- **Outcome**:
  - F1 is two-sided and stratified, with two independent samples.
  - The ranges are contrast-specific: Λ = 2 or 4.
  - Exact miscoverage is 0.1769 with the invalid width and 0.0059 with the valid one (E).
  - The sign test is used only for n_f = 1.
  - A point estimate is no longer called a falsification.
- **My position**: I concur.

**P2-M7.**
- **Claim**: Draft Eq. (6) (p. 6).
- **Objection**: The tag (6) overprinted the Bellman display.
- **Case**: The rendered page.
- **Status**: change.
- **Final**: Eq. (6) defines Q_b(a; π, η) and Eq. (7) defines V_b (p. 6).
- **Outcome**: Fixed. Round 2 then found subscript-call corruption, which round 3 confirms repaired. I inspected the rendered p. 6 again for this edition: there is no overlap and every argument sits outside its subscript.
- **My position**: I concur.

**P2-m1.**
- **Claim**: Draft §11 (pp. 13–14).
- **Objection**: Provenance, as for P1-m2. The scope of the conventional fixed-crop trial was also unclear.
- **Case**: The records.
- **Status**: change.
- **Final**: §11 (p. 18).
- **Outcome**: Corrected. The 67.77 ms/page and 42/60 figures are attributed to a different reader and endpoint, and no efficacy is claimed for the proposed reader.
- **My position**: I concur.
- **Stylistic reservation, not a defect**: The outward text of both papers names internal record identifiers such as WP-0043 and WP-0019. I would have preferred descriptive names, but the referee asked for exact provenance, so I have left them.

**P2-m2.**
- **Claim**: Notation in the Paper II draft.
- **Objection**: π, a, Z, R and α were overloaded.
- **Case**: None needed.
- **Status**: change.
- **Final**: §§4–10.
- **Outcome**: Policies, risk ranges, the signed scalar and the predictive normalizer are disambiguated.
- **My position**: I concur.

**P2-m3.**
- **Claim**: Draft underbrace spacing, abbreviated SHA and DOIs.
- **Objection**: Typography and provenance.
- **Case**: None needed.
- **Status**: change.
- **Final**: §9; closing note (p. 20); References (p. 20).
- **Outcome**: Fixed. In the final edition I also restored a semicolon that Typst had consumed in the closing note (§5, item F3).
- **My position**: I concur.

## 4. Round-2 items (interim pair `a3939a43…` / `b4389bd7…`, report `f06222f3`)

The coordinator made all seven corrections. Round 3 found every one resolved.

| Item | Status | Final location | Original author's position |
| --- | --- | --- | --- |
| P1-R1, first-hit byte carry | change | I §6.1–6.2, pp. 10–12; §8 p. 15; C | Concur. I verified the prefix-freeness and induction proofs, and Prop. 20's (W) ∧ (L). Two conditions together recover the token-aligned special case: aligned edges on both sides, and no earlier raw or overlapping delimiter (p. 12). |
| P1-R2, symmetric versus deployment selection; realized call counts | change | I §4.4–4.5 pp. 8–9; §9.2 pp. 16–18; Table 3 p. 19; §12 p. 24 | Concur. Two prose echoes still used θ_S where the deployment checkpoint was meant. I corrected them (F2). |
| P1-R3, Eq. (19), rollback, Prop. 26(3), bibliography, README | change | I Eq. (19) p. 21; Def. 17 p. 11; Prop. 26 p. 22; References; README | Concur. I corrected the remaining rollback echo below Thm. 19 (F1). |
| P2-R1, 22 garbled formulas | change | II pp. 6, 10, 12, 17–18 | Concur. Visually re-inspected; the pages are unchanged in this edition. |
| P2-R2, range-Λ contrasts, rare harms, cost ranges | change | II §10 pp. 16–18; §12 p. 19 | Concur. |
| P2-R3, checkpoint selection and the shared θ | change | II §8.1 pp. 11–13; §9 pp. 14–16 | Concur. "The strongest validated one-shot" in §12 (p. 19) refers to the comparator selected only by one-pass validation (§8.1, p. 13). All six factorial cells share the common architecture, and r_S^+ challenges the best common-family configuration on identical bytes (§9.1, p. 14). |
| P2-R4, dangling reference, Thm. 8 proof, MAC dimensions, residual width | change, qualifying the referee's suggestion | II pp. 7, 11, 14, 18 | Concur, including the coordinator's qualification. Width 1 is conditional on fixed predictions. Width 2 is needed unconditionally. Round 3 accepted this. |

## 5. Round-3 proof-return (report `f83982f1`, verdict on `cdb94a74` / `ab73edcc`: Accept, Accept)

The proof-return found no claim-changing or readability-breaking issue. It offered three optional copy-edits. I judged all three to be genuine, so I applied them locally. One further change records an identifier the coordinator had verified.

| Item | Accepted-edition wording | Disposition | Final location |
| --- | --- | --- | --- |
| F1 (copy-edit 1) | "If a step is invalid, ω = ⊥, and … commits the stock tuple or halts." This contradicts Def. 17: under (P3) a valid rollback has ω equal to the stock winner, not ⊥. | change: "If the selected branch is invalid but the stock call is valid, Theorem 9 rolls back: ω is the stock winner, committed with the stock cache entry. Only if both are invalid does the step halt, with ω = ⊥, which no gold encoding matches." | I §6.1, paragraph after Thm. 19, p. 11 |
| F2 (copy-edit 2) | The _Deployment_ paragraph wrote θ_S, and §10.2 wrote "the conventional checkpoint θ_S". | change: θ_S^dep in _Deployment_. In §10.2: "a conventionally trained checkpoint (θ_S or θ_S^dep)". | I §9.2 p. 18; §10.2 p. 20 |
| F3 (copy-edit 3) | The closing note rendered as "…dc135 the manuscript reservation". In Typst markup a `;` directly after `#link(...)[...]` ends the code expression and is consumed. | change: escaped `\;`. I also replaced "reservation" with "assignment" to match Paper I and keep administrative wording out. | II closing note, p. 20 |
| F4 (bibliography) | The Cawley–Talbot entry had no identifier. | change: added the JMLR URL that the coordinator verified. | I References [11], p. 27 |

No theorem, proof, number or verdict changes. Because the PDF hashes change, the next independent check should confirm these four edits on the final bytes.

## 6. Coauthor queries

| Query | Status | Final location and response |
| --- | --- | --- |
| I: the closing experiment must separate a point estimate from falsification | change | I §14 pp. 25–26 and (F2) in §12. P(R ≤ G) = 0.3173 at Δ = +0.02. A benefit is refuted only when the upper bound falls below δ_min. |
| I: D = R + G = 0 is not the same as identical strings | change | I §14 p. 26: "Emitted strings may still have changed … and are reported separately". The bound is \|Δ\| ≤ 1 − α^{1/m} = 0.0295 at m = 100. |
| I: the single-pass conventional arm, trained independently or in parallel with validation and test quarantined; budgets | change | I §9.1 p. 16 (shared starting point, quarantined evaluation); §9.3 p. 18 (M1/M2). |
| I: what a cheap fixed-checkpoint pilot cannot answer | change | I §10.2 p. 20. The pilot identifies only Δ_dup(θ_0) and Δ_rep(θ_0). |
| II: common parameterisation, factorial, controls, differentiable loss, solver, selection | change | II §8.1 pp. 11–13, Eqs. (12)–(14); §9.1 pp. 14–15. |
| II: avoid identifying selection only through no-crop versus paid crops; a same-cost alternative | change; illustration open | II §9.1 p. 14 compares paid schedules u and v at matched price, and Table 5 separates acquisition from access. The numeric illustration is in the checker only (see P2-M3). |
| II: shapes, units and amortized costs; no fixed K-to-latency ratio | change | II §9.1 p. 14. Operation ratio 1.1395, explicitly not a time measurement. |
| II: tie outcomes and falsifiers to uncertainty | change | II §10 pp. 16–18; §12 p. 19. |
| II: Eq. (6) overprint | change | II p. 6, Eqs. (6)–(7). |
| Both: header "draft for independent review" | change | Both running headers read "Revised manuscript", and the metadata carries no draft label. |
| Proof domain, II: KL chain rule with R_0 and padding | change | II Thm. 14 and its proof, pp. 9–10. |
| Proof domain, I: free-running iff with multi-token delimiters and EOS | change | I §6, pp. 10–12 (P1-M1, P1-R1). |
| I: lower and upper harm bounds in the Pop/sign-test reading | confirmed | I §14 p. 26: a lower bound above tolerance supports harm. An upper bound above tolerance alone leaves safety uncertified. |
| II: a shared third-party pixel channel | not adopted | Def. 17 (II p. 11) already fixes a single hashed invocation of Γ for both readers. No third-party channel is modelled, so no further notation is needed. |
| II: independent-family accounting for preprocessing, query costs, coverage, latency and failures | confirmed | II §10 pp. 16–18 and §12 p. 19. |

## 7. Bibliography: who checked what

- **Coordinator, not the manuscript author, against publisher-deposited Crossref metadata and primary sources:**
  - DOIs for Li et al. (TrOCR), Geiping et al., Blackwell and Hoeffding (record at coordination commit `34396b4a72db23c5dcd631c39ccdb763178711e1`, `docs/coordination/WP-0048/reference-checks.json`).
  - Later: Clopper–Pearson (1934; DOI 10.1093/biomet/26.4.404), the JMLR record for Cawley–Talbot (2010, vol. 11, 2079–2107), Howard (1966; DOI 10.1109/TSSC.1966.300074) and Chaloner–Verdinelli (1995; DOI 10.1214/ss/1177009939; a review, cited as such).
- **Coordinator, title matching:** the public arXiv titles in `refs.bib` and the DOI titles of Williams–Zipser and Chow. The papers rely on those titles and scopes.
- **Not done:** I made no independent online verification, and nobody replicated the cited results.

## 8. Verification run on the final sources

All checks ran on the exact final files at commit `4ee42f64`. The base interpreter was run as `python -I -S -B` with the standard library only. The typesetting environment held the Python `typst` binding 0.14.9, which embeds compiler 0.14.2, plus PyMuPDF.

| Command | Result |
| --- | --- |
| `python -I -S -B finite-checks.py` | `all 241 checks passed` |
| `python -I -S -B carry_checks.py` | `5 explicit boundary controls and 1248 exhaustive scans passed` |
| `python -I -S -B edition_checks.py` | widths 0.13581 and 0.27162; exact binomial miscoverage 0.17694194 and 0.00589105; zero-event sample 2995; 1,224 ratio tuples; all checks passed |
| `python -I -S -B build.py --python <typeset interpreter> --preview <scratch>` | Paper I: 27 pages, `ed4afb0c…`. Paper II: 20 pages, `52c91fe6…`. Both rebuild byte-identically, with 0 compiler warnings, all fonts embedded, 0 raster images, and page numbers present. |
| `build.py` on the unmodified accepted Paper II source, before my edit | reproduced `ab73edcc…` exactly |
| Committed blobs at `4ee42f64` against built bytes | all 11 deliverable files identical |

**Not run:** the referees' own checkers, since they are independent and their reports record their runs; any OCR, model, GPU, training or native test; and any network access.

**Remaining open items:**

1. The two-factor seed × family interval (I §10.3).
2. The numeric same-cost illustration, held in the checker only (II, see P2-M3).
3. Every performance hypothesis in both papers is unmeasured. No new OCR or reading measurement is reported.

---

## Appendix A. Coordinator-coauthor's response to rounds 1 and 2 (preserved source)

The following is the coordinator's `author-response.md` from the round-3 submission at integration `421e3b93`, with SHA-256 `b49b59003deeafba22994e331dfa02a784aea891c808fc43ba589f0d348dac3a`. It is reproduced byte for byte between the markers. Its first-round section locations refer to the first revision. Its second-round pages and its hash table end at the returned revision. Sections 2–6 above give the final bindings and my position on each item.

<!-- BEGIN COORDINATOR RESPONSE (verbatim) -->
# Response to the first mathematical referee report · response to the manuscript reviews

The first referee report evaluated submission 4875fb3070f7fa29fd48a7356b3e2cefd4906379. Claude Opus 5.5 wrote both submitted papers. After receiving that report Claude rewrote Paper I and expanded the accompanying finite checker. The existing Codex coordinator contributed the revision of Paper II and edited Paper I’s displayed definitions, weighting qualification and decision language. This response is the coordinator’s account of the revisions. The referee is the non-author Gemini session. The original drafts and critique remain part of the record.

## Paper I

| Referee item | Disposition and distinguishing case | Revised section |
| --- | --- | --- |
| P1-M1 | Changed. Correct transmission through a possibly multi-token delimiter is a field-local event. The set of gold emissions includes all preimages under normalization. Each forced state carries the selected branch’s committed contribution. Token exclusion, processor disagreement, insufficient remaining length or an invalid later document can each defeat a local gold-prefix claim. The sufficient log-loss statement now specifies the stock trajectory, its allowed tokens and order preservation. | Gold encodings and the field-local event; From the field to the document; Loss and the field-local decision |
| P1-M2 | Changed. Apply the geometric certificate to score differences where the head identity holds. Exclude zero row differences from the division; treat ties with the declared order. An identical nonlinear repetition penalty can amplify a perturbation and flip the winner. The processed-score criterion continues to apply directly. | The change-of-winner criterion and its geometric corollary |
| P1-M3 | Changed. Distinguish an equal-family mean, a population ratio and a random target conditional on cluster sizes. Two equally frequent strata with sizes 1 and 9 can have population ratio −2/5 but expected two-family conditional target −1/5. The ratio statement specifies finite expected family size and the concentration statement requires bounded sizes. | Sampling model and estimands; Hoeffding intervals at the family level |
| P1-M4 | Changed. The stable checkpoint feeds independent supervised and depth-aware recipes. The once-per-document training pass weights each family by its declared contribution. Its expectation is at fixed parameters, independent of the permutation; reshuffled optimizer iterations do not inherit conditional unbiasedness. Separate capacity, data, update and training-compute controls, fixed positions, freely running selected positions and training randomness. | Conventional post-training and a depth-aware objective; An architecture-by-training design |
| P1-M5 | Changed. Double invalidity halts with the snapshot intact. The two physical calls of feedback are serial; on rollback the first valid result is reusable. Duplicate parity assumes all relevant components deterministic, with isolation of random gates, masks, side state, vision and cross-attention data. | Three arms at selected positions |
| P1-M6 | Changed. Bonferroni gives simultaneous intervals; Holm is applied to specified hypotheses. A direction test on discordant single-field families addresses the mean, while signs alone can reverse the conclusion for multiple unequal changes per family. Zero new critical events can certify a small rate under a declared independent-family model; failure of an upper safety bound alone leaves safety undetermined. At zero mean difference and 0.001 tolerance, the one-sided paired Hoeffding precision criterion needs 5,991,465 families. | Confidence statements; Rare harms; Costs, latency and a decision policy; The smallest discriminating experiment |
| P1-m1 | Added linked two-field spillover and stock-entry-commit variants. A later field can change despite never being selected for extra depth. | A later field that no repeat touched; Committing the stock entry instead |
| P1-m2 | Corrected the mapping-study link and the source of the five stock-score margins. Published score comparisons coexist with a frozen joint mismatch and zero qualified capture rows. | What earlier project records do and do not show |
| P1-m3 | Amended the checker to use the specified duplicate branch/commit convention. Full provenance revisions are stated in the source note. | Three arms; numerical companion; Note on sources |
| P1-m4 | Revised overloaded symbols and mathematical layout. The coordinator checked Li, Geiping, Blackwell and Hoeffding against primary bibliographic records. The original author did not perform that external verification. | Mathematical notation, sources and bibliography |

## Paper II

| Referee item | Disposition and distinguishing case | Revised section |
| --- | --- | --- |
| P2-M1 | Changed. The admissible query set is history-dependent, with an empty-set stopping convention. The budget tables admit each registered cell once. Under independent repeat draws the two-query optimum switches from 1609/500 starting at item 2 to 59/20 starting at item 1. Keeping history and marginalizing the smudge suffices; a larger latent state is an alternative. | Finite-budget stopping; The 58-total invoice |
| P2-M2 | Changed. The posterior TV bound concerns terminal decisions under a common policy. The joint KL includes the law of the initial report, the stopped query sequence and action-conditioned kernels. Undefined posteriors trigger withholding. A separate sequential bound uses distances on both competing policies’ path laws. Zero divergence on an immediate-stop trajectory coexists with sequential regret of 9/5 on an exact one-query invoice. | Misspecified kernels: risk bounds |
| P2-M3 | Replaced the redundant contrast by a fixed-crop training × inference factorial and a separate paid policy × reader design. Both fitted recipes start from the same stable parameters. The one-shot challenge, compute conventions, sample roles and fixed solver are explicit. A hybrid with another reader’s adaptively chosen boxes needs a supported joint law; the result can instead be reported as a free-running total. The no-trigger zero applies only to identical decisions there. | Readers on pixel-identical crops; Experimental design |
| P2-M4 | Changed. The original shared value-only kernel assumes independent registration of the authentic amount. If the wrong quantity box is revisited, the model’s 81/82 contrasts with true posterior 9/10: posting has regret one review unit conditional on that reading, and its specific wrong post has probability 9/100 in the constructed population. | The 58-total invoice, two changes of premise |
| P2-M5 | Changed. An independent master seed and a bounded stopping-time simulator establish the Blackwell comparison. A fixed order handles tied postable values; ties with withholding default to withholding. Contraction requires a nonempty complete state space; alpha zero and the signed scalar example are distinguished. | Information; Loss, units and the posting rule; Anchored refinement |
| P2-M6 | Changed. Compare two independent samples within frozen supported strata and check both directions. An aggregate of 9/10 can conceal class accuracies of 1 and 3/5. A finite lack of discordance does not falsify a population effect. Accuracy, coverage, wrong posts, resource burden and family-level inference govern different decisions. | Estimands, uncertainty and decision policy; The smallest discriminating experiment |
| P2-M7 | Changed. Action cost and Bellman minimization now have separate displayed equations. | Finite-budget stopping |
| P2-m1 | Corrected the F07 and mapper provenance. The Windows fixed-crop observation on 12 pages belongs to a different reader and endpoint; the proposed neural reader and arithmetic-conflict policy have no measured efficacy here. | What earlier project records do and do not show |
| P2-m2 | Updated symbols for policies, risk ranges and the signed scalar update; local definitions distinguish observation and decision variables. | Risk bounds, fixed-crop reader and experimental design |
| P2-m3 | Replaced the path underbrace and included full Git source revisions. Primary bibliographic checks are recorded separately. | Experimental design; Sources and reproducibility |

The original draft’s 193 author assertions and Gemini’s independent first-round 11,019 assertions have both been reproduced. The new author checker reports 241 successful assertions. All are finite constructed or archival numerical checks. The next section reports the changes after the independent second review. Neither paper contains a new measurement of reading performance.


## Responses to the second independent review

The exact interim pair had SHA-256 digests a3939a435a7f650bc319887699fa8631d7a0b93d2b3ce40311e5427a3bb450ae (I) and b4389bd7641a19cd758a25a7fe566627ddcd3dd19a8584549852261f6d34663f (II). Gemini examined both, including its 48 independent revised examples. Its written verdict was Minor Revision on I and Major Revision on II. The coordinator-coauthor revised the following seven items. The first submission and both independent returns remain immutable. The numbering in the original twenty responses refers to its stated revision; the current section and page bindings below locate the final arguments.

| Issue | Response, case and remaining assumption | Current location |
| --- | --- | --- |
| P1-R1 | Changed the local event to the first completed closing delimiter in a byte stream. A decoder snapshot carries already-emitted bytes following the opening. A closing token may also supply bytes of the next segment. A token that contains an entire field takes zero further decisions for that event. The first-hit definition makes minimal token prefixes prefix-free. Global parsing, locator, whole-document failure and any posting gate remain distinct. Five named examples include both overrun and opening carry. | I §6 pp. 10–12; §8 p. 15 |
| P1-R2 | Separated ordinary training, which never evaluates the repeat, from symmetric validation, which evaluates both inference modes. The architecture interaction uses a common symmetric selector. Deployable stock and feedback recipes are additionally selected on their intended arms and named explicitly in Table 3. Matched block counts are per selected position; free-running arms can change both length and number selected. | I §§4, 9–10 and 12 |
| P1-R3 | Corrected the function arguments in Eq. (19), distinguished double-invalid halt from valid rollback, required positive assigned family sizes, and sharpened the ratio numerator range to twice the maximum size. The finite supplement checks the sharpened enclosure on 1,224 tuples. README identifies WP-0043; the uncited Vaswani entry was removed and the original Clopper–Pearson source added. | I §§6 and 11; Sources; README |
| P2-R1 | Repaired typesetting of subscripted function calls and of ratios of sums or expectations. The cost-to-go takes a posterior and history; they are arguments, outside the subscript. The pooled rate divides an entire sum by an entire sum. | II §§5, 7, 8 and 10, pp. 6–7, 9–12 and 16–17 |
| P2-R2 | Changed to a contrast-range formula: width 2 for pairwise differences and 4 for the two interactions. For the reviewer's equally likely ±2 example on 400 families, exact binomial miscoverage is 0.17694194 with the pairwise width and 0.00589105 with the valid interaction width. Cost ranges differ for one arm and two paid arms. An exact independent-family bound covers newly introduced critical postings. | II §10, pp. 16–18; §12 p. 19 |
| P2-R3 | Specified common symmetric reader-validation selection for the factorial, separately selected deployable one-shot and feedback comparisons, finite-grid optimism control, and the shared parameter vector for the repeated visual map. The stronger one-shot must satisfy the declared cost comparison. | II §8 pp. 11–14, §9 pp. 14–16 |
| P2-R4 | Repaired the obsolete theorem-part reference and the admissible-query and tie conventions. The operation-count example now gives patch, state and alphabet dimensions. **Qualification of the suggested residual bound:** for fixed covariates and predictions the Bernoulli residual has width 1 at each observation. Across random families predictions can differ, attaining residuals −1 and +1; width 2 is needed for an unconditional mean without a sharper common bound. This difference has been made explicit. | II §§5, 7, 9 and 10 |

The standard-library extension checks 1,248 exhaustive short delimiter scans, the five explicit boundary cases, the two exact binomial miscoverage probabilities, confidence sample sizes, rare harms, pooling and bounded cost examples. Each program discloses its own denominator. These checks contain no fitted or held-out OCR outcomes.

## Hash binding

| Stage | Paper I SHA-256 | Paper II SHA-256 |
| --- | --- | --- |
| Submitted | fd0f957a0d791c8a72b2f9b681f9c93daf20330b6d246c954d323488ecf4f478 | dfac2f11906656bab222a256d9416e1cb481d98cbdbba26c069bd2d09fb0696a |
| First revision | a3939a435a7f650bc319887699fa8631d7a0b93d2b3ce40311e5427a3bb450ae | b4389bd7641a19cd758a25a7fe566627ddcd3dd19a8584549852261f6d34663f |
| Returned revision | cdb94a74cad83a3187bbc60a5578bb55be7bb25d57d3a9afb4e4c3251ebb78cc | ab73edcc9d3b2106f2500f85319497c8b9d5e41a0435027959dfbafa7a724ff9 |
<!-- END COORDINATOR RESPONSE (verbatim) -->
