# Final Independent Mathematical Referee Verdict — WP-0048 Manuscript Pair

## 1. Attribution, Review Independence, and Edition Binding

- **Independent AI review notice**: This document is the final independent non-author mathematical referee verdict issued by role `eld-rd-reviewer` on branch `review/wp-0048-papers`. It is an **independent AI review**, not journal peer review, academic accreditation, or human endorsement.
- **Referee session and model disclosure**: Continuing the original local conversation opened in Round 1, initialized with **Gemini 4 Neon (XHigh)** (requested CLI flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`). Observed initialization is reported honestly without certifying hidden backend effort. All analysis, counterexamples, rederivations, independent finite checks, and verdicts are authored exclusively by this non-author referee. No manuscript, author checker, or author report was written or amended by the referee. No OCR engine, live neural model, GPU, training run, or network call was executed.
- **Preserved manuscript authorship**:
  - **Claude Opus 5.5 (`eld-owner-probe`)**: Original author of both submitted manuscripts (`4875fb3070f7fa29fd48a7356b3e2cefd4906379`) and their initial 193-assertion checker; rewrote Paper I and expanded `finite-checks.py` to 241 assertions (`a45932c37fdef6a6c6e6ef242ff74c0cd52b6a71`, preserved unmodified across a quota interruption); applied the four final local edits (`4ee42f641b2c3cfbac24f5f4128614d8384e4480`), wrote the definitive `author-response.md` (`493c09911cefdc77e90ccd28dc574992b39a159b`), and published the author research report WP-0048 / 001 (`639c602d5b1110f43d0824647a731224be287fe0`).
  - **eLedgerCare coordinator (Codex)**, coauthor under explicit user authorization: Revised Paper II after Round 1, edited Paper I's displayed definitions, weighting qualification, and decision language, implemented all seven Round-2 corrections (`421e3b9316cb7865c14921aaaa599a81f09835ae`), authored `carry_checks.py`, `edition_checks.py`, and the preserved Appendix A response (`b49b59003deeafba22994e331dfa02a784aea891c808fc43ba589f0d348dac3a`), and verified primary bibliography identifiers against publisher records.
  - **Formatting disclosure for the compiled PDF**: The companion typeset PDF `docs/reviews/WP-0048/Referee-report.pdf` and its standalone Typst source `docs/reviews/WP-0048/Referee-report.typ` were assembled mechanically from the four unedited referee Markdown reports using `docs/reviews/WP-0048/build_referee_pdf.py`, adapted from the coordinator-supplied optional mechanical formatter (`make_report.py`, using isolated Pandoc `3.9` via `pypandoc-binary 1.17` and Typst `0.14.9` / compiler `0.14.2`). The formatter renders Markdown tables as repeating-header Typst booktabs tables and inserts print-only zero-width break opportunities into long raw hashes while leaving all four Markdown source records intact with unbroken machine-copyable hashes. Authorship of every review word, equation, counterexample, and verdict remains exclusively the independent referee's.
- **Preserved immutable referee history**:
  - Round 1 (`first-review.md`, `referee_checks.py`): commit `df6c34b118414329ad9fbc25800a652d18f34979` (`3240afdcf6c44df5d439e44522c3d6fa0dc6848ea6e3facfb1c5750b6d29cb41`, `83071ee3168e445676c1614cd2df4e0b4b23762f93b9946193f1af017b9eab88`) — **unchanged**.
  - Round 2 (`revision-review.md`, `revision_checks.py`): commit `f06222f39c7605c34d3c8eab426b8e42643f9360` (`e93dd1363a2f68eb1a59adb185d6f888e93c563c87edca46eedb092807b4ff86`, `8922c84d2600619dbc383037249dde5585ed4cc62e4ed7c288095b8a1839b251`) — **unchanged**.
  - Round 3 (`proof-return.md`, `proof_checks.py`): commit `f83982f1203ba3b1e353dfbd2012356eda15e42a` (`4a90c647029db0c6898140183a2bffbb50a5b59ea6b93e94477b711a28b73c54`, `2d7e3068836fec827b0aca606c812d6c517484a33a5d3f6e86b04e9288578d20`) — **unchanged**.

---

## 2. Separate Final Publication-Readiness Verdicts

The final-edition PDFs at deliverable commit `4ee42f641b2c3cfbac24f5f4128614d8384e4480` (packaged with `author-response.md` at `493c09911cefdc77e90ccd28dc574992b39a159b` and author report `/001` at `639c602d5b1110f43d0824647a731224be287fe0`) are **not byte-identical** to the Round-3 accepted PDFs (`cdb94a74...` and `ab73edcc...`). Between Round 3 and the final freeze, the original author applied four exact local corrections (`F1`–`F4`: all three non-blocking proof-return copy-edits identified in Round 3 plus one coordinator-verified JMLR URL) without altering any theorem, proof, equation, numerical result, or finite checker. Each change was audited independently on its own merits against source diffs, deterministic rebuilds, and rendered pages.

| Manuscript | Exact Final PDF SHA-256 (`4ee42f64` / `639c602d`) | Pages / Bytes | Final Verdict | Remaining Material Issues |
|---|---|---:|---|---|
| **Paper I**: *Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields* | `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b` | 27 pp. / 828,670 B | **ACCEPT (Publication-ready)** | **None** |
| **Paper II**: *Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops* | `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556` | 20 pp. / 616,177 B | **ACCEPT (Publication-ready)** | **None** |

Both manuscripts are mathematically sound, internally consistent, cleanly typeset, deterministically reproducible, and rigorously scoped to their proved theorems, constructed finite examples, and read-only archival bounds. No major, moderate, or readability-breaking defect remains in either paper.

---

## 3. Exact Cryptographic Lineage and Final-Artifact Verification

### 3.1 Four-Stage Manuscript Lineage

| Edition | Reference Commit / Archive | Paper I PDF SHA-256 (Pages) | Paper II PDF SHA-256 (Pages) | Referee Verdict |
|---|---|---|---|---|
| Round 1 — Original submission (Claude) | `4875fb3070f7fa29fd48a7356b3e2cefd4906379` | `fd0f957a0d791c8a72b2f9b681f9c93daf20330b6d246c954d323488ecf4f478` (20) | `dfac2f11906656bab222a256d9416e1cb481d98cbdbba26c069bd2d09fb0696a` (15) | I: Major Revision; II: Major Revision (`df6c34b1`) |
| Round 2 — Interim revision (Claude + Codex) | `e28142f797690318fef6368e29167254f71c9076` (`revised-for-review.zip`) | `a3939a435a7f650bc319887699fa8631d7a0b93d2b3ce40311e5427a3bb450ae` (27) | `b4389bd7641a19cd758a25a7fe566627ddcd3dd19a8584549852261f6d34663f` (19) | I: Minor Revision; II: Major Revision (`f06222f3`) |
| Round 3 — Proof-return (Codex corrections) | `421e3b9316cb7865c14921aaaa599a81f09835ae` (`corrected-review-submission.zip`) | `cdb94a74cad83a3187bbc60a5578bb55be7bb25d57d3a9afb4e4c3251ebb78cc` (27) | `ab73edcc9d3b2106f2500f85319497c8b9d5e41a0435027959dfbafa7a724ff9` (20) | I: Accept; II: Accept (`f83982f1`) |
| **Final Edition** (accepted + Claude final edits `F1`–`F4`) | Deliverable `4ee42f641b2c3cfbac24f5f4128614d8384e4480`; response `493c09911cefdc77e90ccd28dc574992b39a159b`; `/001` `639c602d5b1110f43d0824647a731224be287fe0` | `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b` (27) | `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556` (20) | **I: Accept; II: Accept** (this verdict) |

### 3.2 Byte-for-Byte Verification of All 13 Final Files (`639c602d`)

Every file in `manifest.json` was hashed independently and verified byte-for-byte against `git show 639c602d5b1110f43d0824647a731224be287fe0:<path>` (13/13 exact matches):

| Repository Path | Bytes | Independently Verified SHA-256 | Independent Audit |
|---|---:|---|---|
| `docs/research/WP-0048/Paper-I.pdf` | 828,670 | `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b` | Byte-identical rebuild, 27 pp., 0 warnings, 0 overflows, 0 broken links |
| `docs/research/WP-0048/Paper-II.pdf` | 616,177 | `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556` | Byte-identical rebuild, 20 pp., 0 warnings, 0 overflows, 0 broken links |
| `docs/research/WP-0048/Paper-I.typ` | 94,526 | `0e3f94e9623bfc01d5b7ee7d8c32f9747e410ce13fb9aff1b13aec36607d30c7` | 3 targeted prose edits (`F1`, `F2`); 0 subscript-call hits |
| `docs/research/WP-0048/Paper-II.typ` | 69,424 | `78a96d2d3fc9dad765ed064795e4fb265507de25f8ae7a89aaa9eebdeb9a998c` | 1 closing-note edit (`F3`); 0 subscript-call hits |
| `docs/research/WP-0048/style.typ` | 4,946 | `a2559101504cd588ad2044ed80b5c32b9603145ea60e7e3a63834a365705c1b8` | Byte-identical to Round 3 |
| `docs/research/WP-0048/refs.bib` | 7,245 | `ddaad23e63507092cadd4ec1ea363b28df5ce62816e94816bc59c5baab78b7b0` | 1 verified JMLR URL added (`F4`: `cawley2010`) |
| `docs/research/WP-0048/build.py` | 4,679 | `17bbab612575eee628132c8a88d19ed8884ed69be90f91698bf30973aece67b9` | Byte-identical; `--check-only` exits 0 |
| `docs/research/WP-0048/finite-checks.py` | 59,665 | `e84f9c936274caf04cc9b963c1a9015a81a7a9a0d48d6847b0e753a36dfdc5c2` | Byte-identical; 241/241 author checks pass (`python -I -S -B`) |
| `docs/research/WP-0048/carry_checks.py` | 1,458 | `932f9e79a1611d2af367f45bf9df376db954d9de286cdd3f935a7cd061ca61ca` | Byte-identical; 5 explicit + 1,248 exhaustive scans pass |
| `docs/research/WP-0048/edition_checks.py` | 1,863 | `ea45e95473aa36396b1b06f758512c5859222155abc22bc2f37f234b608d449b` | Byte-identical; passes (`python -I -S -B`) |
| `docs/research/WP-0048/README.md` | 3,082 | `c4cb5a45dbada24d544bf2af225b5934ca3edbd0de59f953cd8c9f3359c02ebb` | Updated authorship and bibliography verification attribution |
| `docs/research/WP-0048/author-response.md` | 49,097 | `38bd84911886acd5fbdf8c5ec1ae513cb8764ddb80be12d7f4d8d00f3b8ac8e2` | Definitive item-by-item response + verbatim Appendix A (`b49b5900...`) |
| `docs/agent-reports/eld-owner-probe/WP-0048/001_2026-12-04_research_eld-owner-probe.md` | 14,136 | `151756d9a30af7dc62005efb4cbe2af897607a9bda152b3f8f9234044a539dea` | Author `/001` report verified consistent with deliverables |

---

## 4. Independent Audit of the Final-Stage Changes (`421e3b93` to `4ee42f64`)

A full line-by-line unified diff between Round 3 (`421e3b93...`) and the final edition (`4ee42f64...`), coupled with a 110-dpi page-by-page pixel comparison and high-DPI (165-dpi) visual inspection of every altered page, establishes that **only four local edits** touched the manuscript sources:

1. **`F1` — Paper I, §6.1, p. 11 (paragraph after Thm. 19)**: Replaced the residual Round-2 sentence with: *"If the selected branch is invalid but the stock call is valid, Theorem 9 rolls back: $\omega_i^r$ is the stock winner, committed with the stock cache entry. Only if both are invalid does the step halt, with $\omega_i^r = \bot$, which no gold encoding matches."* — **Verified**: completely resolves the surface tension with Definition 17 on the same page.
2. **`F2` — Paper I, §9.2 p. 18 (`_Deployment_`) & §10.2 p. 20**: Updated `_Deployment_` to *"The deployment-selected parameters $\theta_S^{\mathrm{dep}}$"* and §10.2 to *"a conventionally trained checkpoint ($\theta_S$ or $\theta_S^{\mathrm{dep}}$)"*. **Verified**: eliminates the symbol ambiguity against `_Selector_` (p. 17) and Table 3 (p. 19).
3. **`F3` — Paper II, p. 20 (*Sources and reproducibility*)**: Escaped `\;` after the `#link(...)` call so Typst renders the semicolon cleanly instead of terminating code mode, and aligned *"manuscript reservation"* to *"manuscript assignment"*. **Verified visually** on p. 20; Paper II pages 1–19 are **100% pixel-identical** to Round 3 (`ab73edcc...`).
4. **`F4` — `refs.bib` & Paper I p. 27 Ref. [11]**: Added the coordinator-verified JMLR URL (`https://www.jmlr.org/papers/v11/cawley10a.html`) to `cawley2010`, plus transparent authorship and bibliography-check attribution in `README.md`. **Verified visually** on Paper I p. 27; Paper I pages 1–10 and 21–26 are **100% pixel-identical** to Round 3 (`cdb94a74...`), while pages 11–20 reflow cleanly by at most two lines with zero orphaned headings, zero equation collisions, and no theorem, table, or numbered equation changing page.

---

## 5. Complete Accounting of All Round-1 (20) and Round-2 (7) Referee Items

Every item raised across `first-review.md` (`df6c34b1...`) and `revision-review.md` (`f06222f3...`) was rechecked against the final edition (`4ee42f64...`), the definitive `author-response.md` (`493c0991...`), and executable finite checks.

### 5.1 Paper I — Complete Disposition (`P1-M1`–`P1-M6`, `P1-m1`–`P1-m4`, `P1-R1`–`P1-R3`)

| ID | Summary of Objection | Final Location (`ed4afb0c`, 27 pp.) | Independent Verification & Disposition |
|---|---|---|---|
| `P1-M1` | Missing premises in field/document exactness and $\ell_{\mathrm{TF}} < \ln 2 \implies E(v)$ | §6.1 Def. 17, Eq. (7), Lem. 18, Thm. 19 (pp. 10–12); §6.2 Prop. 20, Cor. 21 (p. 12); §7.7 (p. 15); §8 Prop. 22, Rem. 23 (pp. 15–16) | **Resolved.** Byte-stream first-hit formulation with carry $c$, right-hand residual $r_{\mathrm{tail}}$, zero-length encoding, $\nu$-preimages, $T_{\mathrm{rem}}$, stock-arm/guard/processor premises in Prop. 22, and document-level $(W) \land (L)$ verified in `proof_checks.py` and `carry_checks.py`. |
| `P1-M2` | Cor. 14 breaks under identical nonlinear processors, $0/0$ division, reversed tie strictness | Cor. 14 (p. 9), Rem. 15 (p. 10) | **Resolved.** Restricted to difference-preserving processors, $j \in \mathcal{A}\setminus\{a\}$ with $w_j \ne w_a$, corrected `<` vs. `<=` tie strictness, and added $L_P$-Lipschitz remark reproducing our $\rho=2$ counterexample. |
| `P1-M3` | Vacuous $\mathbb{E}[D_f \mid f] = D_f$ in Eq. (17) and conflation of $\Delta_w$ with $\Delta_{\mathrm{pool}}$ | §11.2 Eqs. (17)–(19) (p. 21); §11.3 Prop. 26 (p. 22) | **Resolved.** Distinct $\Delta_{\mathrm{eq}}$, $\Delta_{\mathrm{pool}}$, and size-conditional $\Delta_w(n_1,\dots,n_m)$ with two-stratum verification (`0`, `-2/5`, `-1/5`), plus sharpened $2 n_{\max}$ ratio interval in Prop. 26(3) under $1 \le n_f \le n_{\max}$ a.s. |
| `P1-M4` | Training/selector confounds, single-pass weighting, serial BPTT, missing $I_D$ and $\Delta_{\mathrm{recipe}}^=$, seed randomness | §9.1–9.3 Lem. 24, Eqs. (11)–(14) (pp. 16–18); §10.1–10.3 Table 3, Eq. (15), Prop. 25 (pp. 19–20) | **Resolved (single-seed conditional scope explicit).** Fixed-parameter importance weighting (honestly disclosing reshuffled SGD conditional bias), serial Layer-$L$ BPTT vs. `stop_gradient`, $P_{\mathrm{tr}}$ with delimiters, M1/M2 confounds, $I_S, I_D, \Delta_{\mathrm{recipe}}^=$, range-$\Lambda$ Prop. 25, and explicit §10.3 scope note that multi-seed intervals require an undeveloped two-factor analysis. |
| `P1-M5` | Thm. 9 halt gap, serial repeat calls vs. disjoint branches, incomplete (D1)/(D3) and Lem. 8 | Def. 7, Lem. 8, Thm. 9 (pp. 6–8); Thm. 10, Cor. 11 (p. 8) | **Resolved.** Explicit halt preserving $\sigma_t$ on double invalidity, valid rollback reusing call 0 ($Q=2$), full-step determinism (D1), routing/seeding (D3), and routing/mask/cross-attention inputs in Lem. 8. |
| `P1-M6` | Holm intervals, Hoeffding vs. rare-harm sample size, false $R \le G$ falsification, sign test for $n_f > 1$ | §11.3–11.6 (pp. 22–23); §12 (p. 24); §14 (pp. 25–26) | **Resolved.** Bonferroni intervals vs. Holm tests, exact Clopper–Pearson rare-harm bound [14] (`m=2,995` vs. `5,991,465`), range-2 post-selection (`0.2448`), sign test restricted to $n_f=1$ (`-1/8` mean / `0.6172` reversal cited), point estimates separated from refutation (`0.3173` at $\Delta=+0.02$), and exact $n_{\mathrm{dis}}=0$ bound `0.0295`. |
| `P1-m1` | Spillover and $\kappa^{(0)}$-commit variant unconstructed | §7.7–7.8 (p. 15); §11.6 (p. 23) | **Resolved.** Two-field spillover (`17|17|` vs. `17|71|`) and $\kappa^{(0)}$-commit variant (`517/343/212` grid diffs) added and verified. |
| `P1-m2` | WP-0043 / WP-0041 / WP-0011 provenance conflation | Rem. 16 (p. 10); §13 (p. 25); `README.md` | **Resolved.** F07 margins attributed to WP-0043 stock observer (`0/1` pairs, `0/5` capture rows), WP-0011 unified, and `README.md` aligned. |
| `P1-m3` | Checker duplicate live-cache bug and 8-char SHA | `finite-checks.py`; Note on sources (pp. 26–27) | **Resolved.** Private copies committing $b^*=1$ in `finite-checks.py`; full 40-char SHAs in closing note. |
| `P1-m4` | Symbol collisions, unused `vaswani2017`, bibliography metadata | Notation throughout; References (p. 27) | **Resolved.** Colliding symbols renamed; `vaswani2017` removed; Clopper–Pearson, Howard, Chaloner–Verdinelli DOIs and Cawley–Talbot JMLR URL added (bibliography records checked by coordinator). Breakable theorem splits defended reasonably; zero orphaned headings. |
| `P1-R1` | Delimiter-straddling token breaks Prop. 20 `iff` | §6.1–6.2 (pp. 10–12); §8 (p. 15) | **Resolved.** Generalized to carried start, first-hit $\tau_e(c,\zeta)$, right residual $r_{\mathrm{tail}}$, and zero-length encoding; 5 controls + 1,248 scans + referee UTF-8/overlap/zero-length checks pass. |
| `P1-R2` | Sec. 9.1 vs. 9.2 selector clash & free-running realized counts | §4.4 (p. 8); §9.1–9.2 (pp. 16–18); Table 3 (p. 19); §10.2 (p. 20); §12 (p. 24) | **Resolved.** Conventional training never executes repeat; arm-symmetric $\theta_S, \theta_D$ separated from deployment $\theta_S^{\mathrm{dep}}, \theta_D^{\mathrm{dep}}$ (including final `F2` cleanup); realized counts $T_r, n_{P,r}$ indexed by arm. |
| `P1-R3` | Eq. (19) Typst spacing, rollback consistency, Prop. 26(3) width, bibliography/README | p. 11; Eq. (19) (p. 21); Prop. 26(3) (p. 22); p. 27; `README.md` | **Resolved.** Eq. (19) rendered cleanly; rollback aligned in Def. 17 and (via `F1`) post-Thm. 19 prose; Prop. 26(3) tightened to exact $2 n_{\max}$; `refs.bib` and `README.md` fixed. |

### 5.2 Paper II — Complete Disposition (`P2-M1`–`P2-M7`, `P2-m1`–`P2-m3`, `P2-R1`–`P2-R4`)

| ID | Summary of Objection | Final Location (`52c91fe6`, 20 pp.) | Independent Verification & Disposition |
|---|---|---|---|
| `P2-M1` | Unstated no-repeat-cell filter flipping $b=2,3$ optima; imprecise latent-state statement | Thm. 8, Eqs. (6)–(7) (pp. 6–7); §6 (p. 7) | **Resolved.** Feasible set $\mathcal{A}(\eta)$ with $\min \emptyset = +\infty$ and deterministic tie-breaking explicit; §6 states each cell available at most once under the table kernels; full history vs. latent augmentation clarified. |
| `P2-M2` | Thm. 14 sequential-regret gap (zero KL with regret `9/5`) and $P_G$ notation clash | §7 Thm. 14, Eqs. (8)–(11), Exs. 15–16 (pp. 9–11) | **Resolved.** Thm. 14 scoped to common-policy terminal regret with padded chain-rule KL (Eq. 10) including $(H, R_0)$ and $A_t$; separate two-policy regret bound Eq. (11) $J_P(u_Q) - J_P(u_P) \le C(d(u_Q)+d(u_P))$ independently verified exact and sharp for $\mathrm{TV} \in [0, 1/2]$; zero-KL stopping counterexample (`9/5`, `293/100`, `707/200`) included. |
| `P2-M3` | Redundant Table 5 interaction, missing strong one-shot/Blackwell ceiling, hybrid kernel, split leakage, Eq. (9) control-crop clash | §8.1–8.2 Def. 17, Eqs. (12)–(13), Thm. 18 (pp. 11–14); §9.1–9.3 Eqs. (14)–(16), Tables 5–6 (pp. 14–16) | **Resolved.** Replaced by common-parameter fixed-crop training $\times$ depth factorial (Eq. 14), strong one-shot comparator $r_S^+$, Blackwell pixel ceiling, distinct adaptive policy $\times$ reader interaction (Eq. 15) with joint-law requirements for hybrids, separate 5-way family partition (Table 6), and trigger-gated Eq. (16) (`3/50` vs. `2/25`). (Author transparently notes the numeric same-cost illustration remains in `finite-checks.py` rather than prose — not an error.) |
| `P2-M4` | Value-only crop kernel misses misbound-box trap (`81/82` vs. `9/10`) | §6.3–6.4 (pp. 8–9); §9.1 (p. 14) | **Resolved.** Independent row/column box registration stated as explicit premise and misbinding trap quantified (`9/100` critical post rate). |
| `P2-M5` | Prop. 4(c) seed/cost gaps, Prop. 7(a) ties, Thm. 18 nonempty space / $0^0$ / $\alpha$ overload | Prop. 4 (p. 4); Prop. 7 (p. 6); Thm. 18 (p. 13); Table 4 (p. 14) | **Resolved.** Independent master seed and nonnegative costs in Prop. 4(c); fixed total order on tied postable values and abstention default in Prop. 7(a); nonempty complete space, $k \in \mathbb{N}_0$, $0^0:=1$, and separate scalar symbol $\beta$ in Thm. 18/Table 4. |
| `P2-M6` | One-sided/one-sample/marginal F1, Stage-1 $n_f>1$ sign test and false falsification, Holm/pooling defects | §10 Eqs. (17)–(18) (pp. 16–18); §12 (p. 19) | **Resolved.** Two-sided stratified two-sample Eq. (18) (`0.096` at 400/400) with `9/10` vs. `(1, 3/5)` Simpson blind-spot example; range-$\Lambda$ Eq. (17); rare-harm Clopper–Pearson [15]; sign test restricted; point estimates separated from refutation. |
| `P2-M7` | Draft Eq. (6) tag overprinting display | Eqs. (6)–(7) (p. 6) | **Resolved.** Split cleanly into Eqs. (6) and (7) with zero overprint. |
| `P2-m1` | Archival provenance & WP-0019 Windows OCR scope | §11 (pp. 18–19) | **Resolved.** WP-0043, WP-0011, WP-0047, WP-0019 (`67.77 ms/page`, `42/60`), and WP-0040 (`0` physical families) cleanly scoped and attributed. |
| `P2-m2` | Symbol overloads ($\pi, a, Z, R, \alpha$) | §§4–10 | **Resolved.** Distinct symbols used consistently throughout. |
| `P2-m3` | Underbrace spacing, abbreviated SHAs, DOIs | §9; Closing note & References (p. 20) | **Resolved.** Underbrace removed; full 40-char SHAs and DOIs present; closing-note semicolon restored (`F3`). |
| `P2-R1` | 22 Typst subscript-call corruptions and 3 garbled p. 16 ratios | pp. 6, 10, 12, 17–18 | **Resolved.** All 22 formulas and 3 ratios visually verified crisp; `0` subscript-call defects remain. |
| `P2-R2` | Range-2 Eq. (17) misused on range-4 interactions (`17.69%` miscoverage); missing rare-harm & paired cost bounds | §10 Eq. (17) & *Rare harms and cost ceilings* (p. 17) | **Resolved.** Generalized to contrast range $\Lambda$ (`0.1358`/`0.2716`, `2,952`/`11,805`, exact miscoverage `0.17694194` vs. `0.00589105`), exact Clopper–Pearson (`2,995`), and single-arm $[0, C_a]$ vs. paired paid-arm $[-C_a, C_a]$ (width $2 C_a$). |
| `P2-R3` | Omitted checkpoint-selection criterion & $\Phi_\psi$ vs. $\theta$ clash | §8.1–8.2 Eq. (13) (pp. 12–13); Table 6 (p. 16) | **Resolved.** Shared $\Phi_\theta$; explicit symmetric and deployment selectors; finite-grid optimism $\sqrt{\ln(2 M_v/\alpha)/(2 m_v)}$ and exact $2\times$ ranking-regret bound verified. |
| `P2-R4` | Dangling `"part 3"`, Thm. 8 proof $\mathcal{A}(\eta)$/ties, missing MAC dims, learned-score residual width | pp. 7, 11, 14–15, 18 | **Resolved.** `"the KL bound"` fixed; Thm. 8 proof aligned; exact §9.1 MAC dimensions reproduce every integer (`924,590,080` vs. `1,053,564,928`, ratio `1.1395`); conditional width-1 vs. unconditional width-2 learned-score residual distinction verified mathematically exact (`0.00589105` vs. `0.17694194`). |

---

## 6. Epistemic Summary: Proved, Checked, Reproduced, and Open Scope Limits

1. **Author executable checks re-run by referee on exact final sources (`python -I -S -B`, stdlib only)**:
   - `finite-checks.py`: **241/241** assertions passed (exit 0).
   - `carry_checks.py`: **5** explicit boundary controls + **1,248** exhaustive byte scans passed (exit 0).
   - `edition_checks.py`: all range-$\Lambda$, exact binomial miscoverage, Clopper–Pearson, 1,224 ratio-tuple, and 8-field checks passed (exit 0).
   - `build.py --check-only`: verified embedded fonts, zero raster images, page numbering, metadata, and exact final SHA-256 digests (`ed4afb0c...` and `52c91fe6...`).
2. **Independent referee executable checks (`python -I -S -B`, stdlib only, zero external reads)**:
   - `referee_checks.py` (`df6c34b1`): **11,019/11,019** assertions passed (exit 0).
   - `revision_checks.py` (`f06222f3`): **48/48** assertions passed (exit 0).
   - `proof_checks.py` (`f83982f1`): **3,374/3,374** assertions passed (exit 0).
   - Total independent referee assertions executed and passing across Rounds 1–3: **14,441**.
3. **Independent build, syntax, and visual audits**:
   - Both final `.typ` sources recompiled independently to byte-identical PDFs (`typst 0.14.9` / compiler `0.14.2`, `--ignore-system-fonts`, 0 warnings).
   - Full PDF layout/link/math-syntax scans confirmed 0 margin overflows, 0 broken internal links, 0 unresolved references, and 0 subscript-call parsing errors.
   - Visual inspection confirmed every changed page (Paper I pp. 11–20, 27; Paper II p. 20) plus pixel-identity of all unchanged pages against Round 3.
4. **Confirmed open scope limits (not errors)**:
   - **No empirical measurements**: Both manuscripts remain strictly mathematical/theoretical with finite constructed examples and read-only archival citations (`0` physical families admitted, `0` qualified native captures, `0` measured neural OCR gains or latencies). Every empirical performance hypothesis awaits prospective evaluation.
   - **Conditional inference scope**: Confidence intervals in both papers are conditional on frozen trained/selected/calibrated objects; a two-factor seed $\times$ family interval for multi-seed averages (Paper I §10.3) and unequal-cap paid-arm cost ranges ($[-C_{a,2}, C_{a,1}]$ of width $C_{a,1}+C_{a,2}$) remain outside the stated single-seed and matched-cap derivations.
   - **Author reservations recorded honestly**: Paper II's worked same-cost comparison (`1609/500` adaptive vs. `1619/500` fixed pair with `0.044` vs. `0.0325` expected critical wrong posts) lives in `finite-checks.py` rather than prose; internal provenance labels (`WP-0043`, `WP-0019`, etc.) remain in outward prose to preserve exact auditability.
   - **Bibliography external verification**: Publisher DOI/JMLR checks were conducted by the coordinator (not online by the manuscript author or by this offline referee); no cited external empirical result was replicated.

---

*The three immutable prior referee reports (`first-review.md`, `revision-review.md`, and `proof-return.md`) follow in full in the compiled PDF edition `docs/reviews/WP-0048/Referee-report.pdf`.*
