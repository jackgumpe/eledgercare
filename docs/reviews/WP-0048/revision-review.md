# Independent Interim Revision Referee Report — WP-0048 Manuscript Pair

## 1. Attribution, Scope, and Frozen Revision Binding

- **Role and session**: Continuing independent non-author mathematical referee (`eld-rd-reviewer`, branch `review/wp-0048-papers`), local conversation initialized with **Gemini 4 Neon (XHigh)** (requested flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`; observed initialization disclosed honestly without hidden effort attestation).
- **Status**: Substantive second-round (interim) referee re-examination conducted during an interruption of the original Claude author. First-round artifacts (`docs/reviews/WP-0048/first-review.md` and `docs/reviews/WP-0048/referee_checks.py`, commit `df6c34b118414329ad9fbc25800a652d18f34979`) remain immutable and unchanged. This report does not alter manuscript bytes, does not issue a `/002` canonical report, and does not presume final-edition acceptance once the original author resumes.
- **Frozen interim submission audited**: Integration commit `e28142f797690318fef6368e29167254f71c9076`, archive `docs/coordination/WP-0048/revised-for-review.zip` (738,388 bytes; SHA-256 `66d80d09ff0493f0eeb3da1078e65b359864b034c5a58e979a7befbf9c8ffc8a`). Authorship of the interim revision as declared in `manifest.json`: Claude revised Paper I and expanded `finite-checks.py`, with coordinator edits to Paper I display markup, fixed-parameter sampling scope, and harm decision language; coordinator revised Paper II from Claude's original with Claude's expanded checker and wrote `response.md`.
- **Independent byte and rebuild verification**: Every enclosed file was verified byte-for-byte against both the frozen Git archive and `manifest.json`. Both revised PDFs were independently recompiled from their Typst sources (Typst binding `0.14.9` / compiler `0.14.2`, system fonts ignored) to byte-identical SHA-256 hashes with zero compiler warnings and zero missing cross-references (`Paper-I.typ`: 106 refs, 0 missing; `Paper-II.typ`: 56 refs, 0 missing).

| Frozen Interim Artifact | Pages | Bytes | Independently Verified SHA-256 | Independent Check |
|---|---:|---:|---|---|
| `Paper-I.pdf` | 27 | 826,993 | `a3939a435a7f650bc319887699fa8631d7a0b93d2b3ce40311e5427a3bb450ae` | Byte-identical rebuild, 0 warnings |
| `Paper-II.pdf` | 19 | 596,039 | `b4389bd7641a19cd758a25a7fe566627ddcd3dd19a8584549852261f6d34663f` | Byte-identical rebuild, 0 warnings |
| `Paper-I.typ` | — | 91,930 | `396216be9619aa46c950328b238b908fc3549f568dfd15d4462afa67b8402d22` | Matches Git zip & manifest |
| `Paper-II.typ` | — | 64,899 | `100befe30879d0fb11ac12135ce84dea4262bfcda0fc2d4bf09d260e6a51c200` | Matches Git zip & manifest |
| `finite-checks.py` | — | 59,665 | `e84f9c936274caf04cc9b963c1a9015a81a7a9a0d48d6847b0e753a36dfdc5c2` | 241/241 author checks pass (`python -I -S -B`) |
| `response.md` | — | 8,753 | `97cf7c5770f4e2749df3740c6e7df1494116875a875c30b6d45b756356f1be11` | Matches Git zip & manifest |
| `style.typ` | — | 4,946 | `a2559101504cd588ad2044ed80b5c32b9603145ea60e7e3a63834a365705c1b8` | Matches Git zip & manifest |
| `refs.bib` | — | 7,186 | `a0e1fb6c068828ef205cd900e17ae6083be7ba8f3456e2625e093c38dfa491f8` | Unchanged from Round 1 |
| `build.py` | — | 4,679 | `17bbab612575eee628132c8a88d19ed8884ed69be90f91698bf30973aece67b9` | `--check-only` exits 0 |

- **Independent referee rechecks**: Executed in `docs/reviews/WP-0048/revision_checks.py` (`python -I -S -B`, stdlib only, **48/48** assertions passed, no external files read, no OCR/model/GPU/training/network activity), keeping referee checks distinct from the author's 241 checks and from read-only repository records.

---

## 2. Separate Interim Verdicts

| Manuscript | Exact PDF SHA-256 | Interim Verdict | Outstanding Issues | Summary Assessment |
|---|---|---|---|---|
| **Paper I** | `a3939a435a7f650bc319887699fa8631d7a0b93d2b3ce40311e5427a3bb450ae` | **Minor Revision** | 2 moderate (`P1-R1`, `P1-R2`), 1 minor (`P1-R3`) | All 6 Round-1 major and 4 minor issues are genuinely and rigorously resolved. Core proofs (Thm. 9, 10, 12, 19; Cor. 14, 21; Lem. 18, 24; Prop. 22, 25, 26; Sec. 11.4 Clopper–Pearson rare-harm bound) verify cleanly. Three short targeted fixes remain: a delimiter-straddling edge case in Prop. 20's `iff`, a Sec. 9.1 vs. 9.2 selector wording contradiction, and a Typst subscript slip in Eq. (19). |
| **Paper II** | `b4389bd7641a19cd758a25a7fe566627ddcd3dd19a8584549852261f6d34663f` | **Major Revision** | 3 major (`P2-R1`–`P2-R3`), 1 minor (`P2-R4`) | Core Bayesian/Bellman/Blackwell/two-policy mathematics (Thm. 8, Prop. 4(c), Prop. 7, Thm. 14, Eq. 10–11, Eq. 18, Thm. 18) is now mathematically sound and verified independently. However, the PDF cannot pass in its present state due to: (1) pervasive Typst math rendering corruption affecting **22 expressions** across pp. 6, 10, 12, and 16 (including **3 mathematically garbled ratios** on p. 16 and 5 broken display equations); (2) invalid application of range-2 Eq. (17) to range-4 interactions (`Eq. 14`, `Eq. 15`, actual miscoverage **17.69%** at nominal 5% for $m=400$) plus missing rare-harm and cost-range bounds in Sec. 10; and (3) an omitted checkpoint-selection criterion in Sec. 8/Table 6 alongside a $\theta$ vs. $\Phi_\psi$ mismatch. |

---

## 3. Paper I — Item-by-Item Re-Examination

### 3.1 Disposition of Round-1 Issues (All 10 Addressed)

| Round-1 ID | Status | Independent Verification of Remedy |
|---|---|---|
| `P1-M1` | **Substantively resolved** (1 edge case in `P1-R1`) | Def. 17, Lem. 18 (prefix-free gold encodings with $\nu$-preimages and multi-token delimiter $e$), Thm. 19 (field-local event with length cap $T_{\mathrm{rem}}$), Cor. 21 (stock-path stability at each arm's own forced state), and Prop. 22 (four explicit premises for $\ell_{\mathrm{TF}} < \ln 2 \implies E(v)$, Rem. 23 counterexamples) are sound. Only Prop. 20's document-level `iff` retains a delimiter-straddling token edge case (`P1-R1`). |
| `P1-M2` | **Resolved** | Cor. 14 (p. 9) restricts to difference-preserving processors, excludes $w_j = w_a$ from division, limits rivals to $\mathcal{A}\setminus\{a\}$, and corrects tie-strictness ($\Delta_N < \beta_j$ if $j \prec a$, $\Delta_N \le \beta_j$ if $a \prec j$). Rem. 15 (p. 10) gives the repetition-penalty counterexample and valid coordinatewise $L_P$-Lipschitz bound (`3/5 >= 1/4`, independently verified). |
| `P1-M3` | **Resolved** (markup slip in `P1-R3`) | Sec. 11.2 (p. 21) cleanly separates $\Delta_{\mathrm{eq}}$, $\Delta_{\mathrm{pool}}$, and random size-conditional $\Delta_w(n_1,\dots,n_m)$ with the two-stratum verification (`0, -2/5, -1/5`). Prop. 26 Parts 1–3 are mathematically valid (dividing $\{|\overline{Z}| \le t\}$ by $\overline{n} > 0$ inside the probability event requires no extra union bound; see `P1-R3` for Eq. 19 Typst spacing and $n_f \ge 1$ / $2 n_{\max}$ precision). |
| `P1-M4` | **Substantively resolved** (wording clash in `P1-R2`) | Eq. (11) normalizes by $\sum_t \lambda_t$. Lem. 24 (p. 16) proves importance-weighted single-pass unbiasedness at fixed $\theta$ and honestly discloses conditional bias of reshuffled SGD (independently verified over all $5! = 120$ permutations in `revision_checks.py`: exact `25/4` at every position, conditionally biased on `5/5` starts at step 2). Sec. 9.3 specifies closing delimiters in $P_{\mathrm{tr}}(D)$, serial Layer-$L$ recurrence, exact BPTT vs. `stop_gradient`, and M1/M2 confounds. Table 3 adds $I_D$ and $\Delta_{\mathrm{recipe}}^=$, Prop. 25 gives exact range-$\Lambda$ bounds (`Lambda=2` main, `Lambda=4` interaction: `0.1358` vs. `0.2716` at $m=400$), and Sec. 10.2–10.3 scope the pilot and training-seed randomness. Only Sec. 9.1 vs. 9.2 selector wording needs reconciliation (`P1-R2`). |
| `P1-M5` | **Resolved** | Def. 7 distinguishes candidate branches from serial physical calls inside Repeat (reusing call 0 for rollback at $Q=2$); Lem. 8 adds routing caches, causal mask length $t$, and cross-attention $E$; Thm. 9 adds explicit halt on double invalidity with $\sigma_t$ intact; Thm. 10 expands (D1) to full step determinism and (D3) to state-dependent and document/position-seeded routing. |
| `P1-M6` | **Resolved** | Sec. 11.3 separates Bonferroni simultaneous intervals from Holm step-down tests using exact valid one-sided Hoeffding $p$-values; restricts sign-test mean equivalence to $n_f=1$ (citing `-1/8` mean / `0.6172` rejection for $n_f>1$); Sec. 11.4 introduces exact Clopper–Pearson rare-harm bound on $\pi_{\mathrm{new}}$ (`m=2,995` vs. `5,991,465` Hoeffding, independently verified); Sec. 11.6 gives range-2 post-selection optimism (`0.2448`); Sec. 12 & 14 remove false point-estimate falsification (`P(R <= G) = 0.3173` at $\Delta = +0.02$) and add exact $n_{\mathrm{dis}} = 0$ bound `0.0295` at $m=100$. |
| `P1-m1` | **Resolved** | Sec. 7.7 (2-field spillover, `17|17|` vs. `17|71|`) and Sec. 7.8 ($\kappa^{(0)}$-commit variant, `517/343/212` grid diffs) added and verified. |
| `P1-m2` | **Resolved** | Rem. 16 and Sec. 13 accurately attribute the five F07 margins to WP-0043's stock-only score comparison (`0/1` qualified pairs, `0/5` qualified capture rows) and unify WP-0011's `0/23` and `42/92 -> 69/92` into one study. (`README.md` is outside this zip and must match in the final edition.) |
| `P1-m3` | **Resolved** | `finite-checks.py` now uses private copies for both duplicate branches and commits $b^*=1$; Note on sources (p. 26) gives full 40-char SHAs. |
| `P1-m4` | **Resolved** (see `P1-R3`) | Overloaded symbols cleaned up ($\varepsilon_{\mathrm{rms}}, \varepsilon_{\mathrm{adam}}, \mathsf{m}_k, \mathsf{v}_k, \chi, Q, \Gamma, \varrho, n_{\mathrm{dis}}, \Lambda_X, \Lambda_L$); Li, Geiping, Blackwell, and Hoeffding checked by coordinator against primary records. |

### 3.2 Outstanding / New Issues (Paper I)

- **`P1-R1` (Moderate — Proposition 20 `iff` fails under delimiter-straddling tokens; pp. 10–12)**:
  - *Location*: Paper I, Def. 17 (pp. 10–11) and Prop. 20 (pp. 11–12).
  - *Smallest distinguishing case (`revision_checks.py`: `P1_R1_straddling_delimiter`)*: Let $\mathcal{V}_o = \{\text{"17"}, \text{"|\textbackslash n"}\}$, delimiter $e = \text{"|"}$, $v = \text{"17"}$, $\nu = \mathrm{id}$. If an arm emits $(\text{"17"}, \text{"|\textbackslash n"})$ (common in BPE tokenizers that merge `</td>\n` or `</td><td>` into one token), the decoded string is `"17|\n"`. Under Prop. 20's parser assumption (`ends at the first subsequent occurrence of e`), the extracted content is `"17"`, so $Y_\phi = 1$. Yet under Def. 17, $\mathcal{Z}(v)$ requires $\mathrm{dec}(\zeta) = u e$ (ending exactly with $e$); `"17|\n"` does not end with `"|"`, so $E^r(v)$ is **False**, refuting Prop. 20's `iff`. (A symmetric failure occurs if a token straddles the opening delimiter, e.g., `"<td>1"`, leaving no state $\sigma_{\mathrm{start}}^r$ just after the opening delimiter.)
  - *Required fix*: State explicitly in Def. 17 / Prop. 20 that no ordinary token contains $e$ strictly before its end (and no token straddles the opening delimiter boundary), or generalize the last token of $\mathcal{Z}(v)$ to allow trailing characters after the unique first occurrence of $e$.

- **`P1-R2` (Moderate — Section 9.1 vs. Section 9.2 selector contradiction; pp. 16–17)**:
  - *Location*: Paper I, Sec. 9.1 (p. 16) vs. Sec. 9.2 Selector (p. 17) and Table 3 (p. 19).
  - *Issue*: Sec. 9.1 states `"The conventional recipe never executes the repeat"`, yet Sec. 9.2 selects $\theta_S$ by maximizing the arm-symmetric criterion $\frac{1}{2}(A^{\text{stock}} + A^{\text{repeat}})$ on validation, which executes the repeat arm on $\theta_S$. Moreover, selecting $\theta_S$ using retrofitted repeat performance can pick a suboptimal stock-arm checkpoint for the deployable conventional baseline, biasing $\Delta_{\mathrm{train}} = \mu(\theta_S, 0) - \mu(\theta_0, 0)$ and $\Delta_{\mathrm{recipe}} = \mu(\theta_D, 1) - \mu(\theta_S, 0)$ against conventional fine-tuning.
  - *Required fix*: Scope Sec. 9.1 to conventional *training* (not validation selection), and declare unambiguously which selector governs deployable comparisons ($\Delta_{\mathrm{train}}, \Delta_{\mathrm{recipe}}$) vs. factorial symmetry ($\Delta_{\mathrm{obj}}, I_D$), keeping both reported.

- **`P1-R3` (Minor — Typesetting and statement precision; pp. 11, 21–22)**:
  1. **Eq. (19) (p. 21)**: `Paper-I.typ` line 505 writes `Delta_w(n_1,dots,n_m) &= sum_j w_j mu_D(n_j)` without spaces before `(`, so Typst renders $\Delta_{w(n_1,\dots,n_m)} = \sum_j w_j \mu_{D(n_j)}$ (absorbing both argument lists into subscripts). Insert a space before `(` in both terms.
  2. **Def. 17 / Thm. 19 (p. 11)**: Clarify that $\omega_i^r(\zeta) = \bot$ denotes a *halting* (double-invalid) step, whereas a valid stock rollback under Thm. 9(P3) yields the rolled-back stock winner and commits $\kappa^{(0)}$.
  3. **Prop. 26 Part 3 (p. 21)**: State $n_f \ge 1$ a.s. explicitly (ensuring $\overline{n} > 0$ and well-defined $D_j$). Note also that for fixed $\Delta_{\mathrm{pool}} \in [-1, 1]$, $n_j(D_j - \Delta_{\mathrm{pool}}) \in [-n_{\max}(1+\Delta_{\mathrm{pool}}), n_{\max}(1-\Delta_{\mathrm{pool}})]$ has exact width $2 n_{\max}$ (`revision_checks.py`), so the printed $4 n_{\max}$ is valid but $2\times$ conservative.
  4. **Final-edition hygiene**: Confirm `README.md` (absent from this interim zip) fixes the WP-0041/WP-0043 margin attribution and confirm remaining unverified DOIs/unused `vaswani2017` in `refs.bib`.

---

## 4. Paper II — Item-by-Item Re-Examination

### 4.1 Disposition of Round-1 Issues

| Round-1 ID | Status | Independent Verification of Remedy |
|---|---|---|
| `P2-M1` | **Resolved** (markup broken in `P2-R1`) | Thm. 8 introduces explicit history-dependent $\mathcal{A}(\eta)$ with $\min\emptyset = +\infty$; Sec. 6 (p. 7) explicitly restricts each cell to one query in the budget tables; Sec. 6.3 ("Two changes of premise", p. 9) reports the independent-repeat optima (`59/20` starting at `i1` for $b=2$, `387131/160000` for $b=3$) and Sec. 5 (p. 7) clarifies history marginalization vs. latent-state augmentation. |
| `P2-M2` | **Mathematically resolved** (markup broken in `P2-R1`; dangling ref in `P2-R4`) | Thm. 14 (pp. 9–10) scopes the posterior TV/KL bound to fixed-policy terminal regret, requires positive history probability under $P$ and $Q$, distinguishes lower-case posteriors $p_G, q_G$ from capital marginals $P_G, Q_G$ in Eq. (9), gives exact stopping-time/action-conditioned KL chain rule in Eq. (10) (independently matched to direct KL `0.6131` to $<10^{-12}$), adds $|J|L_W$ scaling, and introduces the valid two-policy sequential bound Eq. (11) $J_P(u_Q) - J_P(u_P) \le C(d(u_Q) + d(u_P))$ alongside the `9/5, 293/100, 707/200` counterexample. Independently verified Eq. (11) on underconfident ($b=1..3$), overconfident ($b=1$: regret `68/5`), and a new disjoint-support zero-likelihood case (`regret=23/100 <= 801/50` when $\mathrm{KL}=\infty$). |
| `P2-M3` | **Partially resolved** (`P2-R3` remains) | Redundant Table 5 interaction replaced by the 6-cell identical-pixel factorial Eq. (14) plus paid policy $\times$ reader interaction Eq. (15); strong one-shot challenge $r_S^+$ and Blackwell ceiling added; off-policy hybrid caveats added; Table 6 splits Reader validation from Policy validation; Eq. (16) restricts zero untriggered effect to strictly gated policies (`3/50` vs. `2/25` with control crops). However, Reader-validation checkpoint selection is now unspecified and Eq. (13) retains an undefined $\Phi_\psi$ (`P2-R3`). |
| `P2-M4` | **Resolved** | Sec. 6.3 (pp. 8–9) explicitly states the independent amount-column registration premise and works the misbound-quantity-box trap (`81/82` vs. true `9/10`, regret `1`, population wrong-post prob `9/100`). |
| `P2-M5` | **Resolved** | Prop. 4(c) (p. 4) specifies the independent master seed, bounded losses, and complete inductive stopping-time simulator proof with $c \ge 0$; Prop. 7 (p. 6) specifies fixed total tie-order on postable values and empty-candidate abstention; Thm. 18 (p. 13) adds nonemptiness, $k \in \mathbb{N}_0$, $0^0 := 1$, and renames Table 4's signed coefficient to $\beta$. |
| `P2-M6` | **Partially resolved** (`P2-R2` remains) | Eq. (18) (p. 17) introduces a mathematically valid two-sided, stratified, two-sample Hoeffding calibration band ($t_s = \sqrt{\frac{1}{2}\ln(2 J_s/\alpha)(m_c^{-1}+m_t^{-1})}$, verified `0.0960` at $m_c=m_t=400$), citing the `3/4, 1/4` aggregate blind spot; Sec. 10 separates Holm tests from Bonferroni intervals, notes the random size-conditional target, restricts sign-test claims for $n_f > 1$, and removes Sec. 12's false point-estimate falsification. However, Sec. 10/12 misapplies range-2 Eq. (17) to range-4 interactions and omits rare-harm and cost-range bounds (`P2-R2`), while p. 16 garbles three inline ratio formulas (`P2-R1`). |
| `P2-M7` | **Original collision resolved; new markup defect (`P2-R1`)** | Splitting Bellman into Eq. (6) and Eq. (7) eliminates the Round-1 `(6)` tag collision and left-margin overhang, but introduces subscript-call corruptions across Eq. (6)–(7) and elsewhere (`P2-R1`). |
| `P2-m1`–`P2-m3` | **Resolved** | WP-0043 (`M`, `0/1`, `0/5`), WP-0011, WP-0019 (`67.77 ms/page`, `42/60`), and WP-0040 provenance accurately stated; policy/range/scalar symbols disambiguated; Eq. (8) underbrace removed; full 40-char SHAs provided. |

### 4.2 Outstanding / New Issues (Paper II)

- **`P2-R1` (Major — Pervasive Typst math rendering corruption breaking 22 formulas across pp. 6, 10, 12, 16)**:
  - *Locations and exact rendered defects* (visually confirmed on the frozen PDF `b4389bd7...` at 250 DPI and programmatically cataloged):
    1. **Three mathematically garbled inline ratios on p. 16 (Sec. 10, `Paper-II.typ` line 372)**: unparenthesized Typst `/` binds tighter than sums and expectations, rendering:
       - `sum_f n_f D_f / sum_f n_f` as $\sum_f n_f \frac{D_f}{\sum_f} n_f$;
       - `w_f=n_f/sum_g n_g` as $w_f = \frac{n_f}{\sum_g} n_g$;
       - `bb(E)[n_f D_f]/bb(E)[n_f]` as $\mathbb{E}\frac{[n_f D_f]}{\mathbb{E}}[n_f]$.
    2. **Nineteen subscript-absorbed function calls** (Typst parses `_x(y)` as a subscript `x(y)` unless separated by a space `_x (y)` or parenthesized `_(x)(y)`):
       - **Page 6, Thm. 8, Eqs. (6)–(7)** (lines 148, 150): $Q_{b(a; \pi, \eta)}$ (twice) and $V_{b(\pi, \eta)}$;
       - **Page 10, Thm. 14, Eq. (8) & proof** (lines 241, 242, 247): $r_{p(d)}$, $p_{g(h)}$ (twice), $q_{g(h)}$, $r_{p(d_q)}$, $r_{p(d_p)}$, $r_{q(d_q)}$ (twice), $r_{q(d_p)}$ (twice);
       - **Page 10, Two-policy bound, Eq. (11) & proof** (lines 257–258): $J_{P(u_Q)} - J_{P(u_P)}$, $J_{Q(u_Q)}$, $J_{Q(u_P)}$;
       - **Page 12, Sec. 8.1 & Eq. (12)** (lines 280, 282, 285): $E_{\theta(z)}$, $s_0 = F_{\theta(E_{\theta(z)})}$, and $L_{k(\theta; z, y)}$.
  - *Required fix*: Parenthesize numerators/denominators (or use escaped inline `\/`) on p. 16, insert spaces before `(` in all 19 subscripted function calls, rebuild, and visually audit every modified equation in the rendered PDF.

- **`P2-R2` (Major — Invalid range-2 confidence bound applied to range-4 interactions `Eq. 14` & `Eq. 15`, plus missing rare-harm and cost-range bounds; pp. 14, 16–18)**:
  - *Location*: Paper II, Sec. 9.1 (Eqs. 14–15, p. 14), Sec. 10 (Eq. 17 & "Predeclared decisions", pp. 16–17), and Sec. 12 (p. 18).
  - *Smallest distinguishing case (`revision_checks.py`: `P2_R2_interaction_range4_violation`)*: Sec. 12 directs: `"run the six common-family cells of (14) ... Use (17) and the calibration audit above for the locked decision."` Yet Eq. (17) ($t_\alpha = \sqrt{2\ln(2/\alpha)/m}$) assumes family differences of range $2$ ($[-1, 1]$), whereas four-cell interactions $I_{\mathrm{train}} = (M_{a,K}-M_{a,0}) - (M_{s,K}-M_{s,0})$ (Eq. 14) and $I_{\mathrm{policy}}$ (Eq. 15) take family-level values $D_f^I \in [-2, 2]$ of **range 4**. Take $n_f = 1$ with $(Y_{a,K}, Y_{a,0}, Y_{s,K}, Y_{s,0}) = (1,0,0,1)$ ($D_f^I = +2$) or $(0,1,1,0)$ ($D_f^I = -2$) with probability $1/2$ each ($\mathbb{E}[D_f^I] = 0$). At $m = 400$, Eq. (17) gives nominal 95% half-width $0.1358$, whose **exact two-sided miscoverage probability is `0.1769` (17.69% — over $3.5\times$ the nominal 5% rate!)**. Valid range-4 Hoeffding requires $\sqrt{8\ln(2/\alpha)/m}$ (`0.2716` at $m=400$, exact miscoverage `0.0059`; `11,805` families vs. `2,952` for half-width `0.05`).
  - *Related decision-rule omission (Sec. 10, p. 17)*: "Predeclared decisions" requires simultaneous upper confidence bounds below the critical-risk ceiling $\kappa_{\max}$ and added-cost ceiling, yet states no range-$b c_{\max}$ cost interval and no rare-harm Bernoulli/Clopper–Pearson bound on family-level new critical events (unlike Paper I Sec. 11.4; under Eq. 17 alone, $\kappa_{\max} = 0.001$ still needs `5,991,465` families).
  - *Required fix*: State the general range-$\Lambda$ contrast bound $\sqrt{\Lambda^2 \ln(2/\alpha)/(2 m)}$ (with $\Lambda = 2$ for pairwise contrasts, $\Lambda = 4$ for interactions Eq. 14 & Eq. 15), give the bounded-range cost interval (range $b c_{\max}$), and add the exact rare-harm bound for $\kappa_{\max}$ (matching Paper I Sec. 11.4).

- **`P2-R3` (Major — Unspecified reader-validation checkpoint selection criterion and $\theta$ vs. $\Phi_\psi$ contradiction; pp. 12–15)**:
  - *Location*: Paper II, Sec. 8.1 (p. 12), Sec. 8.2 Eq. (13) (pp. 12–13), Sec. 9.1 Eq. (14) (p. 14), Table 6 (p. 15).
  - *Issue*: (1) Table 6 instructs `"Select one checkpoint per recipe, plus the strong one-shot challenge, before calibration"`, but revised Sec. 8 omits the checkpoint selection metric (and selection-optimism bound) completely. If the conventional recipe $s$ is selected by validation accuracy at $k=0$ while depth-aware recipe $a$ is selected at $k=K$, the factorial interaction $I_{\mathrm{train}} = A_a - A_s$ in Eq. (14) suffers the exact selector-arm confound resolved in Paper I Sec. 9.2. (2) Sec. 8.1 mandates a common weight-tied parameter vector $\theta \in \mathbb{R}^p$ for both readers, yet Eq. (13) immediately writes $\Phi_\psi(s_k, z)$ with an undefined parameter symbol $\psi$.
  - *Required fix*: State the exact Reader-validation checkpoint selection criterion (addressing arm symmetry vs. deployment-arm selection, plus selection optimism) and reconcile $\Phi_\psi$ with the common parameter vector $\theta$ (or define $\psi \subseteq \theta$ explicitly).

- **`P2-R4` (Minor — Dangling reference, proof detail, and self-contained MAC specification; pp. 7, 11, 14, 17)**:
  1. **Page 11 (`Out of support`, line 266)** still refers to `"part 3"` of Theorem 14 after Theorem 14's numbered parts were removed; replace with `"the KL bound"`.
  2. **Page 7 (Thm. 8 proof, line 156)**: write `acquires some a in A(eta)` (and note tie-breaking toward stopping / fixed cell order if deterministic deployment is intended).
  3. **Page 14 (Sec. 9.1, line 327)**: the illustrative MAC counts (`847,249,408` etc., independently verified in `revision_checks.py`) omit the underlying dimensions (`d=512, n_u=64, n_s=16, patch=16, ch=3, layers=4, alphabet=96`) from the PDF text; state them in one parenthetical phrase so the PDF is self-contained.
  4. **Page 17 (Sec. 10, line 376)**: for a frozen learned model's calibration audit on independent families, note explicitly that $Y - \hat{p} \in [-\hat{p}, 1-\hat{p}]$ has length $1$ (giving one-sample Hoeffding $\sqrt{\ln(2 J_s/\alpha)/(2 m_{\mathrm{audit}})}$). Also verify remaining unverified DOIs in `refs.bib` before final edition.

---

## 5. Scope Limits Preserved

No empirical accuracy, latency, calibration, or training-seed outcome is established by either manuscript or by this offline mathematical re-examination. Final-edition byte verification and a combined referee PDF await the original author's resumption, final revisions, and complete itemized response.
