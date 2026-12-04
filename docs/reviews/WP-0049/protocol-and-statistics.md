# WP-0049 Preregistered Evaluation Protocol, Expected Cases & Statistical Plan

- **Owner:** `eld-rd-reviewer` (independent non-author and held-out custodian; Gemini 4 Neon, extra-high effort requested)
- **Frozen before seeing author source or any prediction.** No post-hoc decision gate, parser edit, threshold retuning, or family exclusion is permitted after first held-out access.
- **Theoretical basis:** WP-0048 Paper I (`ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b`) and WP-0048 Paper II (`52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556`).

## 1. Scientific Questions & Scope Separation

WP-0049 tests two **separately identified** empirical pilot questions on Baidu Unlimited-OCR-2 (`0480966938291445591f69f08a13b041c073a96a`):

1. **Conventional supervised fitting at stock depth ($\Delta_{\text{train}}$):** Does bounded image-conditioned native supervised fitting ($\le 16$ training pages, $\le 6$ validation pages from disjoint families, $\le 16$ optimizer updates, frozen seed/recipe, validation checkpoint selected by free-running exact-field rate) improve literal printed-field exactness on 6 fresh out-of-distribution synthetic layout families compared with the frozen starting checkpoint $\theta_0$ under the identical free-running greedy inference path?
2. **Output-fed final-block repeat at fixed weights ($\Delta_{\text{rep}}(\theta_0)$, $\Delta_{\text{rep}}(\theta_S)$, and interaction $I_S$):** Separately qualified after duplicate parity proof, does one output-fed final-block repeat ($K=1, Q=2$) recover more literal printed fields than it damages relative to the compute-matched content-neutral duplicate ($K=0, Q=2$), at measurable incremental block-evaluation and wall-clock latency cost?

Per `docs/coordination/WP-0049/assignment.md`, conventional fitting proceeds independently of recurrent admissibility; a recurrence failure or hold leaves conventional training and scoring open. No recurrent-model fitting ($\theta_D$) is released in WP-0049.

## 2. Held-Out Corpus Constraints & Independence From Training Design Space

The author's training and validation families are constrained to:
> *simple roman sans top heading regular 2-column borderless or horizontal-rule layouts*.

Without disclosing private layout blueprints, fonts, coordinates, seeds, or truth values, the custodian constructed and programmatically validated 6 genuinely new, mutually distinct English synthetic transaction document families in `~/eLedgerCare-Speed/WP-0049/sealed/` (committed publicly via SHA-256 digests in [sealed-commitments.json](sealed-commitments.json)):

- **Zero historical lineage reuse:** No historical eLedgerCare fixtures (`F01`–`F08`, WP-0009/WP-0011/WP-0013 families, Packet B, or legacy work-order templates) or earlier family generators were used.
- **Structural separation verified programmatically:** Each of the 6 held-out families violates the declared training design class along $\ge 3$ independent structural dimensions (spanning non-sans and mixed typography lineages, non-2-column structural containers, full-bordered grids/cards/panels, non-top-heading / inverted / sidebar / landscape compositions, and diverse unambiguous label-to-value spatial bindings).
- **Comparable text range & verified legibility:** Healthy raster resolution (`2000..2600` $\times$ `1850..2900` px RGB PNG, zero metadata chunks), minimum WCAG target contrast ratio `8.62:1` (AAA $\ge 7.0$), minimum target glyph height `12.01 px` even after downsampling to the native `1024 px` global view, zero overlapping text bounding boxes, exact count `1` of `'Reference'` and `1` of `'Amount'` per page, zero distractor-value collisions, and leading-zero `Reference` values plus diverse decimal cent patterns (`00`, `0x`, `x0`, `xy`) included.
- **Custodial sealing:** Master 256-bit CSPRNG seed, per-page seeds, renderer, geometry, `truth.json`, and private manifest stay exclusively in `~/eLedgerCare-Speed/WP-0049/sealed/`; blind `sealed/input/pages.json` + 6 opaque-ID PNGs contain zero truth, seeds, or family metadata.

## 3. Preregistered Evaluation Cells & Contrasts

Let $\theta_0$ denote the untouched pinned Q0 checkpoint (`theta_0_frozen`) and $\theta_S$ denote the validation-selected conventionally fitted checkpoint (`theta_s_fitted`). Let arms $r \in \{0=\text{stock},\ \text{dup}=\text{duplicate},\ 1=\text{repeat}\}$.

For each assigned field $i \in \{1, \dots, n_f\}$ ($n_f = 2$: `Reference`, `Amount`) in held-out family $f \in \{1, \dots, m\}$ ($m = 6$, total assigned fields $N = \sum_{f=1}^m n_f = 12$), arm $(\theta, r)$ yields outcome $O_{f,i}(\theta, r) \in \{\mathrm{C}, \mathrm{X}, \mathrm{A}, \mathrm{Fl}\}$ and exactness indicator $Y_{f,i}(\theta, r) = \mathbf{1}[O_{f,i}(\theta, r) = \mathrm{C}]$.

### Single-Arm Metrics (Reported for Every Scheduled Arm, Including Failed/Stopped Arms)
- Exactness (equal-family and field-pooled; equal here because $n_f \equiv 2$):
  $$\hat{\mu}(\theta, r) = \frac{1}{m}\sum_{f=1}^m \frac{1}{n_f}\sum_{i=1}^{n_f} Y_{f,i}(\theta, r) = \frac{C}{N}.$$
- Coverage (posted fraction): $\widehat{\mathrm{Cov}}(\theta, r) = (C + X)/N$.
- Critical wrong rate: $\widehat{\mathrm{Crit}}(\theta, r) = X/N$.
- Abstention rate: $A/N$; Runtime/decode failure rate: $Fl/N$.
- Field-type stratification (`Reference` out of 6; `Amount` out of 6) and per-family exact rates $\bar{Y}_f \in \{0, 0.5, 1\}$.
- Cost & resources: cold load time (seconds, separate), warm synchronized wall time per page (median, mean, p95, max in seconds), output token counts $T_r$, selected positions $n_{P,r}$, physical final-block calls, total block evaluations $L T_r + n_{P,r}$ ($L=12$), peak CUDA allocator allocated/reserved bytes and device peak (bytes and GiB).

### Paired Contrasts (All Computed on Identical 6 Families / 12 Assigned Fields)

| Contrast | Formula | Range $\Lambda$ | Primary question | Gate condition |
| --- | --- | :---: | --- | --- |
| $\Delta_{\text{dup}}(\theta_0)$ | $\mu(\theta_0,\text{dup}) - \mu(\theta_0,0)$ | — | Implementation parity check (must be exact `0` + byte/state identical) | F1 gate for frozen repeat |
| $\Delta_{\text{dup}}(\theta_S)$ | $\mu(\theta_S,\text{dup}) - \mu(\theta_S,0)$ | — | Implementation parity check at fitted weights | F1 gate for fitted repeat |
| $\Delta_{\text{train}}$ | $\mu(\theta_S,0) - \mu(\theta_0,0)$ | $2$ | Stock-depth supervised fitting effect | Admissible independently of Phase 2 |
| $\Delta_{\text{rep}}(\theta_0)$ | $\mu(\theta_0,1) - \mu(\theta_0,\text{dup})$ | $2$ | Output-fed final-block repeat at frozen weights (calls matched per selected pos.) | Admissible iff F1 passes at $\theta_0$ |
| $\Delta_{\text{rep}}(\theta_S)$ | $\mu(\theta_S,1) - \mu(\theta_S,\text{dup})$ | $2$ | Output-fed final-block repeat at fitted weights (calls matched per selected pos.) | Admissible iff F1 passes at $\theta_S$ |
| $I_S$ | $\Delta_{\text{rep}}(\theta_S) - \Delta_{\text{rep}}(\theta_0)$ | $4$ | Architecture-by-training interaction | Admissible iff F1 passes at both $\theta_0$ and $\theta_S$ |

For every paired contrast, [scorer.py](scorer.py) reports:
- Paired counts: `both_correct`, `recovered` ($R$: $0 \to 1$), `damaged` ($G$: $1 \to 0$), `both_incorrect` ($0 \to 0$).
- Full $4 \times 4$ transition table over $(\mathrm{C}, \mathrm{X}, \mathrm{A}, \mathrm{Fl}) \to (\mathrm{C}, \mathrm{X}, \mathrm{A}, \mathrm{Fl})$.
- `new_critical_wrong` (transitions $\{\mathrm{C}, \mathrm{A}, \mathrm{Fl}\} \to \mathrm{X}$), `repaired_critical_wrong` ($\mathrm{X} \to \{\mathrm{C}, \mathrm{A}, \mathrm{Fl}\}$), `both_wrong_same_string`, `both_wrong_changed_string`, and `string_changed_without_correctness_change`.
- Family-level contrast vector $D_f^c \in [-\Lambda/2, +\Lambda/2]$ for $f = 1, \dots, 6$.

## 4. Uncertainty Quantification, Pilot Power Limits, and Fixed-Design vs Random-Family Caveats

### 4.1 Family-Cluster Intervals & Rare-Harm Bounds (Conditional on Frozen $\theta_0, \theta_S$, Rules, and Scorer)
Assuming families $f_1, \dots, f_m$ are treated as independent draws from a family distribution $\mathfrak{F}$ with arbitrary within-family dependence between `Reference` and `Amount` and across arms (Paper I Prop. 3 & Prop. 4; Paper II Eq. (12)):

1. **Two-sided Hoeffding $(1 - \alpha)$ interval** for a contrast of full range $\Lambda$:
   $$\overline{D}^c \pm \Lambda \sqrt{\frac{\ln(2 / \alpha)}{2m}}.$$
   - **Exact $m = 6$ numerical values ($\alpha = 0.05$):**
     - Pairwise contrast ($\Lambda = 2$, nominal $\alpha = 0.05$): half-width $t_{0.05} = \sqrt{2 \ln(40) / 6} = 1.1089$ (Bonferroni across $k = 3$ co-primary contrasts, $\alpha / 3$: $t_{0.05/3} = 1.2644$).
     - Four-cell interaction $I_S$ ($\Lambda = 4$, nominal $\alpha = 0.05$): half-width $t_{0.05} = 2.2178$.
   - **Honest interpretation:** At $m = 6$, distribution-free Hoeffding intervals exceed the feasible range $[-1, 1]$ (or $[-2, 2]$) and are **vacuous by construction**. This pilot cannot reject a null population threshold $\Delta \le \delta_{\min}$ under Hoeffding bounds, nor refute modest effects via an upper Hoeffding bound alone.

2. **Rare-harm family-level upper bound** (Paper I §6.4): Let $B_f = \mathbf{1}[\text{family } f \text{ has } \ge 1 \text{ new critical wrong posting}]$ and $\pi_{\text{new}} = \mathbb{P}(B_f = 1)$. The exact one-sided $(1-\alpha)$ Clopper–Pearson upper bound is $1 - \alpha^{1/m}$ when $\sum B_f = 0$, and exact binomial tail inversion otherwise:
   - At $m = 6, \alpha = 0.05$: even **0/6** families with a new critical wrong post yields $\pi_{\text{new}} \le 1 - 0.05^{1/6} = 0.3930$ (`39.3%`); **1/6** yields $\pi_{\text{new}} \le 0.5818$; **2/6** yields $\pi_{\text{new}} \le 0.7287$.
   - Certifying $\pi_{\text{new}} \le 0.001$ requires $2,995$ zero-event families. This pilot **cannot certify low critical-harm risk**; however, any observed new critical wrong post is a concrete, finite observed harm.

3. **Exact family-level sign test caveat** (Paper I §6.3): Because $n_f = 2$ fields per family, $D_f \in \{-1, -0.5, 0, +0.5, +1\}$ has unequal nonzero magnitudes. The sign test tests whether the **median** discordant family is positive, not the mean $\Delta_{\text{eq}}$. At $m = 6$, even 6/6 positive families gives one-sided $p = 1/64 = 0.015625$, while 5/6 gives $p = 7/64 = 0.109375$.

### 4.2 Fixed-Design vs Random-Family Uncertainty (Critical Distinction)
The 6 held-out families were **deliberately authored by the independent custodian** to span structurally diverse out-of-distribution layouts distinct from the training class — they are **not** an i.i.d. random draw from real-world customer ledgers. Accordingly, every final report must present two clearly separated interpretations:
- **Fixed-design factual reading:** Exact deterministic outcomes (recoveries, regressions, new critical wrong posts, failures, wall time, block evaluations, memory peaks) on these 6 specific fresh out-of-distribution synthetic families, conditional on the single frozen training seed/recipe. Zero sampling variance is claimed for the fixed 6-page benchmark, and zero statistical generalization to customer documents is inferred.
- **Random-family uncertainty reading:** The Hoeffding, Clopper–Pearson, and sign-test calculations above show how wide population uncertainty remains even if these 6 families were treated as independent draws from a hypothetical synthetic-family generator — establishing explicitly why WP-0049 is a **bounded empirical feasibility pilot**, not a deployment or product-promotion certification.

### 4.3 Predeclared Falsifiers & No Post-Hoc Gate
- **F1 (Hard implementation falsifier):** Any stock-vs-duplicate mismatch in `raw_text_sha256`, `token_ids_sha256`, `finish_reason`, `output_token_count`, `committed_state_hash_at_selected`, or `physical_final_block_calls` invalidates the duplicate/repeat efficacy claim for that checkpoint (Paper I Corollary 1).
- **No post-hoc gate:** Neither agent may alter the scorer, normalization $\nu$, field definitions, position selector, checkpoint choice, or inclusion criteria after any held-out page is decoded. All observed outcomes — positive, null, negative, or failed — will be reported verbatim on the full $m = 6 / N = 12$ denominator.

## 5. Preregistered Synthetic Control Cases (Verified Offline Before Any Model Run)

The independent synthetic control suite [test_scorer.py](test_scorer.py) locks 35 deterministic CPU tests covering:
- Native Baidu HTML tables (2-col KV, 4-col KV, 4-col all-`<td>` vertical strip, alternating F07 colon rows, 3×2 card tables without colons, `<th>`/`<thead>`, `colspan`/`rowspan`, 3-col `Label | : | Value`, HTML entities, inline cell `Label: Value | ...`).
- Native Baidu `<BLOCK>...<FORK>` and `<|ref|>/<|det|>` spatial bindings (horizontal adjacent, vertical stacked, intra-block 2-line, inline colon, dotted leaders).
- Markdown pipe tables and plain/bold/multi-pair text lines.
- False cross-field bind defenses (adjacent target labels, concatenated fields without delimiters, shared spatial value collision, ambiguous right-vs-below spatial ties, ambiguous multi-row columns including mid-table alpha rows, ambiguous stacked plain lines, prose and compound-label non-matches).
- Leading-zero preservation and zero-fuzzy-editing literal strictness (`0042` vs `42`, `$12.50` vs `$12.5` vs `12.50` vs `$ 12.50`, wrong numeric and wrong alphabetic uniquely bound strings -> `X`).
- Missing and duplicated labels -> `A`.
- Runtime errors, OOM, timeouts, halts, length truncation, empty outputs, and missing pages -> `Fl` in full $N$ denominator; warmup exclusion; schema/hash/duplicate-record rejection; F1 parity pass and injected-defect detection; and Paper I/II exact statistical identities.
