# Independent Proof-Return Referee Report — WP-0048 Manuscript Pair

## 1. Attribution, Scope, and Exact Edition Binding

- **Role and session**: Continuing independent non-author mathematical referee (`eld-rd-reviewer`, branch `review/wp-0048-papers`), local conversation initialized with **Gemini 4 Neon (XHigh)** (requested flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`; observed initialization disclosed honestly without hidden effort attestation).
- **Review stage**: Round-3 proof-return verification addressing all seven Round-2 items (`P1-R1`–`P1-R3` and `P2-R1`–`P2-R4`). Prior referee artifacts remain immutable and untouched: Round 1 (`docs/reviews/WP-0048/first-review.md`, `docs/reviews/WP-0048/referee_checks.py`, commit `df6c34b118414329ad9fbc25800a652d18f34979`) and Round 2 (`docs/reviews/WP-0048/revision-review.md`, `docs/reviews/WP-0048/revision_checks.py`, commit `f06222f39c7605c34d3c8eab426b8e42643f9360`). This report does not alter manuscript bytes, does not write a `/002` canonical report or final-edition referee PDF, and does not presume final-branch publication prior to original-author confirmation.
- **Frozen proof-return submission audited**: Integration commit `421e3b9316cb7865c14921aaaa599a81f09835ae`, archive `docs/coordination/WP-0048/corrected-review-submission.zip` (756,834 bytes; SHA-256 `2a11006aff95e08d301314d09041fab74423a7481a7a498f6091e078c456f5d5`).
- **Independent byte, rebuild, and layout verification**: Every file in the frozen submission matched both `manifest.json` and the committed Git archive byte-for-byte (13/13 files). Both PDFs were independently recompiled from their Typst sources (Typst binding `0.14.9` / compiler `0.14.2`, isolated scratch workspace) to byte-identical SHA-256 hashes with zero warnings, zero margin overflows, zero broken internal cross-references, and zero remaining Typst subscript-call parsing bugs (`_[A-Za-z0-9]+(` count = `0` in both `.typ` files).

| Frozen Proof-Return Artifact | Pages | Bytes | Independently Verified SHA-256 | Independent Check |
|---|---:|---:|---|---|
| `Paper-I.pdf` | 27 | 827,479 | `cdb94a74cad83a3187bbc60a5578bb55be7bb25d57d3a9afb4e4c3251ebb78cc` | Byte-identical rebuild, 0 warnings, 0 layout defects |
| `Paper-II.pdf` | 20 | 616,173 | `ab73edcc9d3b2106f2500f85319497c8b9d5e41a0435027959dfbafa7a724ff9` | Byte-identical rebuild, 0 warnings, 0 layout defects |
| `Paper-I.typ` | — | 94,323 | `23503f5bdbffb8dee55c126c75702e3ae1ce6fb21a9056bc2782268bfbbb702d` | Matches Git archive & manifest; 0 subscript-call hits |
| `Paper-II.typ` | — | 69,424 | `3b76c3f77ad20ce50a4052073d6bb531d72aad22b4bc82092d0b2beaacd8198b` | Matches Git archive & manifest; 0 subscript-call hits |
| `style.typ` | — | 4,946 | `a2559101504cd588ad2044ed80b5c32b9603145ea60e7e3a63834a365705c1b8` | Matches Git archive & manifest |
| `refs.bib` | — | 7,183 | `cacb2eea7baf4bed16f5716e82c0554a5ae5285cd770f0761098cee5e9c758db` | Matches Git archive & manifest |
| `build.py` | — | 4,679 | `17bbab612575eee628132c8a88d19ed8884ed69be90f91698bf30973aece67b9` | `--check-only` exits 0 |
| `finite-checks.py` | — | 59,665 | `e84f9c936274caf04cc9b963c1a9015a81a7a9a0d48d6847b0e753a36dfdc5c2` | Author check: 241/241 pass (`python -I -S -B`) |
| `carry_checks.py` | — | 1,458 | `932f9e79a1611d2af367f45bf9df376db954d9de286cdd3f935a7cd061ca61ca` | Author check: 5 controls + 1,248 scans pass (`python -I -S -B`) |
| `edition_checks.py` | — | 1,863 | `ea45e95473aa36396b1b06f758512c5859222155abc22bc2f37f234b608d449b` | Author check: passes (`python -I -S -B`) |
| `README.md` | — | 2,555 | `a9e7eb9b21324573b5eae68179c1c7c60fe903d7474f741c142e99406762795d` | Matches Git archive & manifest |
| `author-response.md` | — | 13,421 | `b49b59003deeafba22994e331dfa02a784aea891c808fc43ba589f0d348dac3a` | Matches Git archive & manifest |
| `manifest.json` | — | 1,436 | `01bd14eb67eae583ac21960eec042a55b304e5d680543f561bb33038fc2649db` | Matches Git archive |

- **Independent referee checks**: Executed in `docs/reviews/WP-0048/proof_checks.py` (`python -I -S -B`, Python stdlib only, **3,374/3,374** assertions passed, zero external reads, zero OCR/model/GPU/training/network activity), distinct from the authors' three scripts (`finite-checks.py`, `carry_checks.py`, `edition_checks.py`) and from prior read-only repository records.

---

## 2. Separate Publication-Readiness Verdicts

| Manuscript | Exact Audited PDF SHA-256 | Publication-Readiness Verdict | Remaining Claim-Changing or Readability-Breaking Issues | Summary Basis |
|---|---|---|---|---|
| **Paper I** (27 pp.) | `cdb94a74cad83a3187bbc60a5578bb55be7bb25d57d3a9afb4e4c3251ebb78cc` | **Publication-ready (Accept)** | **None** | All three Round-2 items (`P1-R1`–`P1-R3`) and all ten Round-1 items are mathematically resolved and independently verified. Byte-stream carried-start / first-hit / zero-length semantics, rollback definitions, symmetric vs. deployment checkpoint separation, Eq. (19) typography, and the sharpened $2 n_{\max}$ ratio interval in Prop. 26(3) all hold. Two tiny non-blocking copy-edits are noted in Section 4 for optional polish if the author edits before final lock. |
| **Paper II** (20 pp.) | `ab73edcc9d3b2106f2500f85319497c8b9d5e41a0435027959dfbafa7a724ff9` | **Publication-ready (Accept)** | **None** | All four Round-2 items (`P2-R1`–`P2-R4`) and all ten Round-1 items are completely resolved and visually verified. All 22 previously garbled formulas and ratios now typeset cleanly; range-$\Lambda$ contrasts, exact miscoverage, Clopper–Pearson rare-harm limits, paired cost ceilings, symmetric/deployment checkpoint selection, exact MAC dimensions, conditional vs. marginal learned-score residuals, and Eq. (11)'s two-policy regret bound are mathematically verified. |

---

## 3. Item-by-Item Verification of Revised Obligations

### 3.1 Paper I (`P1-R1`–`P1-R3`)

1. **`P1-R1` — Carried start, first-hit closing delimiter, right-hand residual, and zero-length encoding (Sec. 6.1–6.2, Sec. 8; pp. 10–12, 15)**: **Resolved.**
   - *Rederivation*: Definition 17 now operates on byte strings with nonempty ordinary-token byte strings and nonempty closing delimiter $e$, starting at the real token-boundary snapshot $\sigma_{\mathrm{start}}^r$ after the token ending the opening delimiter, carrying its trailing suffix $c$ (possibly empty). The first-hit index $\tau_e(c, \zeta) \in \{0, 1, \dots, |\zeta|, \infty\}$ defines preceding value bytes $u$ (required to decode validly under the declared encoding) and retained right-hand residual $r_{\mathrm{tail}}$, with $\mathcal{Z}_c(v) = \{\zeta \in V_o^* : \tau_e(c, \zeta) = |\zeta|,\, \nu(u) = v\}$.
   - *Boundary checks (`proof_checks.py`)*: Verified all five author controls plus referee edge cases: (i) zero-length hit $\zeta = \varepsilon$ with $T_{\mathrm{rem}} = 0$ (where $\mathcal{Z}_c(v) = \{\varepsilon\}$ for exact carry `17|x` and $\mathcal{Z}_c(v) = \emptyset$ for wrong carry `19|x`, and Prop. 22's empty sum $\ell_{\mathrm{TF}} = 0 < \ln 2$ holds vacuously); (ii) empty value $u = b""$ with right residual `|rest`; (iii) overlapping delimiter `aa` with carry `a` and token `ab` governed by first hit (`u = b""`, `r_tail = b"b"`); (iv) multi-byte UTF-8 split validly across carry and token (`0xC2` + `0xA3 17|x` $\to$ `£17`) versus truncated invalid UTF-8 (`0xC2` + `|x`, rejected); and (v) Lemma 18 prefix-freeness including the empty prefix, Theorem 19 equivalence, Proposition 20's document-level `iff`, and Corollary 21.

2. **`P1-R2` — Symmetric vs. deployment checkpoint selection and realized free-running cost counts (Sec. 4.4, 9.1–9.2, Table 3, Sec. 12; pp. 8, 16–19, 24)**: **Resolved.**
   - *Verification*: Section 9.1 now states unambiguously that the conventional training pass never executes the repeat. Section 9.2 retains arm-symmetric checkpoints $\theta_S, \theta_D$ for the nine-cell factorial ($I_S, \Delta_{\mathrm{obj}}, I_D$) while defining separate deployment checkpoints $\theta_S^{\mathrm{dep}}$ (stock-only validation) and $\theta_D^{\mathrm{dep}}$ (repeat-arm validation) for $\Delta_{\mathrm{train}}, \Delta_{\mathrm{recipe}}^=, \Delta_{\mathrm{recipe}}$ in Table 3, explicitly flagging selection-procedure effects. Sections 4.4 and 12 distinguish matched calls *per selected position* from arm-specific realized free-running counts $T_r, n_{P,r}$ ($L T_r$ vs. $L T_r + n_{P,r}$, reported per arm).

3. **`P1-R3` — Eq. (19) typography, rollback semantics, sharpened Prop. 26(3), `refs.bib`, and `README.md` (pp. 11, 21–22, 27)**: **Resolved.**
   - *Visual & rebuild check*: Eq. (19) (p. 21) renders cleanly as $\Delta_w(n_1, \dots, n_m) = \sum_j w_j \mu_D(n_j)$ with zero subscript collapse. Paper I fits cleanly on 27 pages.
   - *Rollback check*: Definition 17 (p. 11) now sets $\omega_i^r(\zeta) = \bot$ only when the step halts (both candidates invalid), and specifies that a valid rollback uses the stock winner and stock cache entry $\kappa^{(0)}$, making $\mathrm{Commit}_r$ and Theorem 19 consistent with Theorem 9(P3) (`proof_checks.py` confirms valid rollback can satisfy $E^r(v)$ while double-invalid halt fails $E^r(v)$). (See Section 4 for one non-blocking prose echo below Theorem 19.)
   - *Sharpened Prop. 26(3) rederivation (p. 22)*: Assuming $1 \le n_f \le n_{\max}$ a.s., each centered numerator term $Z_j = n_j(D_j - \Delta_{\mathrm{pool}})$ satisfies $\mathbb{E}[Z_j] = 0$ and lies in $[-n_{\max}(1 + \Delta_{\mathrm{pool}}),\, n_{\max}(1 - \Delta_{\mathrm{pool}})]$, whose width $2 n_{\max}$ is exact and independent of $\Delta_{\mathrm{pool}}$. Dividing $\{|m^{-1}\sum_j Z_j| \le 2 n_{\max}\sqrt{\ln(2/\alpha)/(2m)}\}$ by $\overline{n} \ge 1$ inside the event proves $|\hat{\Delta} - \Delta_{\mathrm{pool}}| \le (2 n_{\max}/\overline{n})\sqrt{\ln(2/\alpha)/(2m)}$ and recovers Part 1 identically at $n_{\max} = 1$ (verified in `proof_checks.py`).
   - *Bibliography & provenance*: Unused `vaswani2017` removed; `clopper1934` added with DOI (`10.1093/biomet/26.4.404`); DOIs added for `chaloner1995` and `howard1966`; `README.md` accurately separates WP-0043 score records from WP-0041 provenance.

### 3.2 Paper II (`P2-R1`–`P2-R4` and Two-Policy Bound)

4. **`P2-R1` — Typesetting of all 22 affected formulas and ratios (pp. 6, 10, 12, 17)**: **Resolved.**
   - *Visual inspection*: Every single Round-2 target was visually checked at high resolution on the rendered PDF pages: Eq. (6)–(7) (`Q_b(a; \pi, \eta)`, `V_0(\pi, \eta)`, `V_b(\pi, \eta)`, `V_{b-1}(u_{a,o})`, p. 6); Eq. (8)–(11) (`r_p(d)`, `p_g(h)`, `q_g(h)`, `r_p(d_q)`, `r_p(d_p)`, `r_q(d_q)`, `r_q(d_p)`, `J_P(u_Q)`, `J_P(u_P)`, `J_Q(u_Q)`, `J_Q(u_P)`, p. 10); §8.1 and Eq. (12) (`E_\theta(z)`, `F_\theta(E_\theta(z))`, `L_k(\theta; z, y)`, p. 12); and all three p. 17 ratios (`(\sum_f n_f D_f)/(\sum_f n_f)`, `w_f = n_f/(\sum_g n_g)`, `\mathbb{E}[n_f D_f]/\mathbb{E}[n_f]`), plus Eq. (18) (p. 18). All render crisply with unambiguous precedence and zero overlaps.

5. **`P2-R2` — Range-$\Lambda$ contrasts, exact miscoverage, rare harms, and paired cost ceilings (Sec. 10, p. 17)**: **Resolved.**
   - *Rederivation (`proof_checks.py`)*: Eq. (17) generalizes to $\overline{D} \pm \Lambda \sqrt{\ln(2/\alpha)/(2m)}$ for any contrast $\sum_i c_i = 0$ with $\Lambda = \sum_i |c_i|$. All reported widths and sample sizes verify exactly ($\Lambda = 2$: `0.3507` at $m=60$, `0.1358` at $m=400$, `2,952` for `0.05`; $\Lambda = 4$ for Eqs. 14–15: `0.2716` at $m=400$, `11,805` for `0.05`), as do the exact $\pm 2$ binomial miscoverage probabilities (`0.17694194` for narrow width vs. `0.00589105` for valid width).
   - *Rare harms & cost ceilings*: Exact Clopper–Pearson upper bound $1 - \alpha^{1/m}$ (`2,995` for $p \le 0.001$ at one-sided $\alpha = 0.05$) properly upper-bounds family critical-rate increase. Single-arm family-mean charge and zero-baseline increments in $[0, C_a]$ ($C_a = b c_{\max}$) take width $C_a$, while paired differences between two paid arms in $[-C_a, C_a]$ explicitly take width $2 C_a$.

6. **`P2-R3` — Checkpoint selection and shared parameter vector $\theta$ (Sec. 8.1–8.2, pp. 12–13)**: **Resolved.**
   - *Verification*: Eq. (13) now uses shared $\Phi_\theta$. Section 8.1 specifies the arm-symmetric Reader-validation selector for Eq. (14) (mean of $k=0$ and $k=K$ exact-string rates, earliest-step tie-break), the separate deployment-depth pairing (explicitly labeled for selection-procedure effects), the finite-grid simultaneous deviation bound $\sqrt{\ln(2 M_v/\alpha)/(2 m_v)}$ without independence across candidate scores, and the exact factor-of-2 ranking-regret bound $A_{j^*} - A_{\hat{j}} \le 2 t$ (tightness verified in `proof_checks.py`).

7. **`P2-R4` — Dangling reference, Thm. 8 proof, MAC dimensions, and conditional vs. marginal learned-score residuals (pp. 7, 11, 14–15, 18)**: **Resolved.**
   - *Dangling reference & Thm. 8*: `"part 3"` on p. 11 is replaced by `"the KL bound"`. Theorem 8's proof (p. 7) uses feasible set $\mathcal{A}(\eta)$ (consistent with $\min \emptyset = +\infty$ on p. 6) and states deterministic tie-breaking (stop first, then fixed query order).
   - *MAC ledger verification (`proof_checks.py`)*: Using the exact dimensions newly stated on p. 14 ($P=64$ patches of $16\times 16\times 3$, $d=512$, $L=4$ encoder layers with $d_{\mathrm{ff}}=2048$, $T=16$ readout positions, $V=96+1=97$), every reported integer reproduces identically: encoding $64\cdot 768\cdot 512 + 4(4\cdot 64\cdot 512^2 + 2\cdot 64^2\cdot 512 + 2\cdot 64\cdot 512\cdot 2048) = 847{,}249{,}408$; cached K/V $2\cdot 64\cdot 512^2 = 33{,}554{,}432$; tied visual pass $16(2\cdot 512^2 + 2\cdot 64\cdot 512 + 2\cdot 512\cdot 2048) = 42{,}991{,}616$; readout $16\cdot 512\cdot 97 = 794{,}624$; $k=0$ total $924{,}590{,}080$; $k=3$ total $1{,}053{,}564{,}928$; ratio $1.139494\approx 1.1395$.
   - *Conditional vs. marginal learned-score residuals (p. 18)*: The authors' mathematical qualification of our Round-2 remark is **exact and accepted**. Conditional on prespecified covariates and frozen predictions $p_j$, each binary residual $Y_j - p_j \in [-p_j, 1 - p_j]$ has width **1**, giving valid conditional half-width $\sqrt{\ln(2 J_s/\alpha)/(2 m_{\mathrm{audit}})}$ centered at the sample-conditional mean $\frac{1}{m}\sum_j (\mu_j - p_j)$ (`proof_checks.py`: exact miscoverage `0.00589105 <= 0.05` at fixed $p_j = 1/2$). Unconditionally across random families with varying predictions $p_j \in [0, 1]$, residuals can span $[-1, 1]$ of width **2**, where misusing width 1 yields `0.17694194` miscoverage on balanced Rademacher residuals while width 2 restores `0.00589105 <= 0.05` — exactly as Section 10 now states.

8. **Two-policy regret bound re-check (Paper II, Eq. 11, p. 10)**: **Verified exact and sharp.**
   - *Rederivation (`proof_checks.py`)*: For bounded total trajectory loss $f \in [0, C]$ ($C = b c_{\max} + |J| L_W$) shared across $P$ and $Q$, shifting by $C/2$ gives $|J_P(u) - J_Q(u)| \le C\,\mathrm{TV}(L_P^u, L_Q^u) = C\,d(u)$. Inserting $J_Q(u_Q) - J_Q(u_P) \le 0$ proves $J_P(u_Q) - J_P(u_P) \le C(d(u_Q) + d(u_P))$, and `proof_checks.py` verifies exact attainment for every $\mathrm{TV} = \varepsilon \in [0, 1/2]$.

---

## 4. Unresolved Issues, Optional Copy-Edits, and Scope Limits

- **Remaining claim-changing or readability-breaking errors**: **None** in Paper I; **None** in Paper II.
- **Optional non-blocking proof-stage copy-edits** (do not alter any theorem, proof, or verdict; noted solely in case the original author edits before final-branch confirmation):
  1. *Paper I, p. 11 (commentary four lines below Thm. 19)*: `"If a step is invalid, \omega_i^r = \bot, and by Theorem 9 the arm commits the stock tuple or halts."` — This echoes pre-revision wording; since Definition 17 (same page) already states $\omega_i^r(\zeta) = \bot$ *only* when the step halts (while a valid rollback uses the stock winner and stock cache entry), tightening this commentary line to `"If both candidates are invalid (step halt), \omega_i^r = \bot and by Theorem 9 the arm halts"` eliminates minor surface tension with Definition 17.
  2. *Paper I, p. 18 (`_Deployment_` paragraph) & p. 20 (Sec. 10.2)*: `_Deployment_` writes $\theta_S$ where `_Selector_` (p. 17) and Table 3 (p. 19) designate $\theta_S^{\mathrm{dep}}$ for conventional deployment; similarly Sec. 10.2 refers to `"the conventional checkpoint \theta_S"` when listing contrasts that include both $\theta_S$ and $\theta_S^{\mathrm{dep}}$.
  3. *Paper II, p. 20 (*Sources and reproducibility*)*: Missing punctuation between the base SHA and `"the manuscript reservation is ..."`.
- **Confirmed scope limits (not errors)**:
  - *Purely mathematical / synthetic status*: Both manuscripts prove formal properties and verify finite constructed examples; zero physical documents, neural weights, OCR outputs, hardware latencies, or empirical gains are executed or claimed (`0` physical families, `0` qualified native captures).
  - *Conditional inference scope*: Confidence intervals in both papers are conditional on frozen trained/selected/calibrated objects; multi-seed training variance (Paper I Sec. 10.3) and unequal-cap paid-arm cost differences (where paired cost range generalizes from $[-C_a, C_a]$ of width $2 C_a$ to $[-C_{a,2}, C_{a,1}]$ of width $C_{a,1} + C_{a,2}$) lie outside the stated single-seed and matched-cap derivations and are honestly bounded.
  - *Support and parser assumptions*: Paper I Prop. 20 assumes an opening-to-first-closing-delimiter parser (with whole-document condition $(W)$ retained for non-prefix-local parsers); Paper II Thm. 14's KL bound requires $P_{H,G} \ll Q_{H,G}$ on a common policy, and Eq. (11)'s two-policy bound requires path-law control on the unchosen policy $u_P$ as well as $u_Q$.

---

## 5. Verification Ledger

| Check Layer | Executor | Result | Scope |
|---|---|---|---|
| Frozen archive vs. `manifest.json` & Git `421e3b93...` | Referee | **13/13** exact SHA-256 matches | Byte integrity of proof-return submission |
| Author finite checkers (`finite-checks.py`, `carry_checks.py`, `edition_checks.py`) | Author scripts re-run by referee (`python -I -S -B`) | **Exit 0** (241 checks; 5 controls + 1,248 scans; edition checks) | Author constructed examples |
| Deterministic Typst rebuild + `build.py --check-only` + PyMuPDF/regex audit | Referee | **Byte-identical** both PDFs, 0 warnings, 0 overflows, 0 broken refs, 0 subscript-call bugs | Typography, layout, cross-references |
| Visual page inspection | Referee | **26 high-DPI pages + 5 contact sheets** inspected | All modified/formerly corrupted equations and tables |
| Independent Round-3 finite checks (`docs/reviews/WP-0048/proof_checks.py`) | Referee (`python -I -S -B`, stdlib only) | **3,374/3,374 assertions passed** | Independent rederivation & boundary cases |
| Prior immutable referee suites (`referee_checks.py`, `revision_checks.py`) | Referee (`python -I -S -B`) | **11,019/11,019 and 48/48 passing** (unchanged) | Continuity across Rounds 1–3 |
