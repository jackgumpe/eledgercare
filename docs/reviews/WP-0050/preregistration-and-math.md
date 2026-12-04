# WP-0050 Preregistered Evaluation Protocol, Mathematical Model, Decision Table & Custody Commitments

- **Owner:** `eld-rd-reviewer` (independent non-author and held-out custodian; Gemini 4 Neon, extra-high effort requested).
- **Branch / Worktree / Base:** `review/wp-0050-located-fields` in `w050-review`, base `597c007f9d54a3dbd41a45d6426b8838542a39fa`, WP-0050 reservation `ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0`.
- **Independence & Freeze State:** Authored and frozen **before inspecting any WP-0050 author candidate code** (`w050-author` unread) and **before any native GPU inference exists**. No canonical `/002` report is published on this pre-execution turn.
- **Executable Public Artifacts (CPU-only):**
  - Independent raster-grounded oracle verifier: [oracle_verifier.py](oracle_verifier.py)
  - Independent located-field & provenance scorer (importing frozen WP-0049 `scorer.py` + `scorer_v1_1.py` directly): [wp50_scorer.py](wp50_scorer.py)
  - SAFE CPU control & adversarial verification suite: [test_wp50_controls.py](test_wp50_controls.py)
  - Public opaque sealed commitments: [sealed-commitments.json](sealed-commitments.json) (`opaque_freeze_sha256 = 67e4982e110003be56a3d59756b47f03a1cbe71af5aba9a83c0c9ef8242c679f`)

---

## 1. Scientific Question, Mechanism, Baseline & Empirical Motivation

**Scientific question.** When the pinned Baidu Unlimited-OCR-2 decoder (`0480966938291445591f69f08a13b041c073a96a`, $L=12$ decoder layers, $d=1280$, $|\mathcal{V}|=129\,280$) applies one output-fed repeat of its final decoder layer ($Q=2, K=1$) at `field-v1`-selected decode steps under the frozen 1,536-token cap, *what mechanism actually changed* relative to ordinary stock decoding and its compute-matched content-neutral duplicate ($Q=2, K=0$)? Specifically, WP-0050 decomposes changes into four empirically separable phenomena:

1. **Native termination:** clean native EOS stop (`clean_native_stop`) versus token-cap truncation (`capped_length`) or runtime halt/error.
2. **Marked visible content completeness:** how much of the page's complete declared visible printed inventory is geometrically aligned and literally exact (separating single-cell localization from multi-item merges and detecting clean stops that silently omit visible text).
3. **Same-location glyph reading:** whether the uniquely located emitted glyph string at a target value's own source pixel region changed from a wrong actual literal to exact (`corrected_misread_same_location`), versus newly appearing, remaining absent, merging, or tying.
4. **End-to-end field ownership and provenance:** whether the prior frozen blind selector (`WP-0049 scorer_v1_1`) posts the exact literal *and* whether its chosen native evidence region geometrically belongs to the target value's own single marked cell versus a wrong owner (distractor, other target field, target label, unrelated content), a multi-item/table union, a spatial tie, or an unboxed/unknown region.

**Baseline & empirical motivation.** Ordinary uninstrumented `theta0-stock::stock` (no depth hooks, no sidecar) is the reference reader and timing baseline. In the closed WP-0049 pilot (development evidence only; `51ffcfe5`), `theta0-stock` scored `12/12` across six synthetic families, conventional step-8 LoRA head fitting (`e66457db...`) scored `8/12` (including one capped page `F4`), and `fitted::repeat` finished `F4` cleanly to yield `10/12` with `0` newly wrong fields under independent `scorer_v1_1` versus `9/12` and `1` newly wrong under author scorer v2. WP-0049 did not carry page-wide pixel-grounded item inventories or separate location-level reading from end-to-end field ownership. WP-0050 isolates those mechanisms on six fresh predeclared families before any inference is released.

---

## 2. Six-Family Fresh Cohort, Custody Isolation & Raster-Grounded Oracle

### 2.1 Strata Allocation & Blind Boundary

Six fresh, mutually distinct synthetic English document layout families ($m=6$ pages, $n_f=2$ assigned fields per page, $N=12$ target fields per arm) were generated offline with a fresh 256-bit OS CSPRNG seed strictly under private custodian storage (`%USERPROFILE%/eLedgerCare-Speed/WP-0050/sealed/`):

| Assigned Stratum | Families | Scientific Role |
|---|---:|---|
| `long_termination_stress` | 2 | High declared item density stressing the 1,536-token budget and late-page target emission |
| `spatial_ownership_distractors` | 2 | Proximate same-shape 4-digit codes and dollar amounts across panel/card/column gutters |
| `readable_recognition_controls` | 2 | Uncongested, crisp layouts isolating literal glyph reading (leading zeros, commas, cent endings) |

All six families use six mutually disjoint Windows TTF font families with zero overlap against WP-0049 train/validation fonts (`arial`, `verdana`, `tahoma`, `segoeui`, `calibri`, `trebuc`), zero reuse of historical eLedgerCare fixtures, zero occurrences of the words `reference` or `amount` outside the two exact target labels, and zero distractor-to-target value collisions.

**Strict custody separation:**
- **Blind input transferred for native GPU runs:** `%USERPROFILE%/eLedgerCare-Speed/WP-0050/sealed/input/` containing **only** `pages.json` (`{"pages":[{"id":..., "image":"<opaque>.png", "sha256":...}, ...]}` in CSPRNG-shuffled frozen order) and the 6 RGB PNGs (`0` PNG text metadata chunks `tEXt`/`zTXt`/`iTXt`).
- **Private custodian-only assets (outside Git, never exposed to provider or author):** `sealed/truth.json` (canonical schema `{"pages": {page_id: {"width", "height", "stratum", "family", "items": [{"id", "role", "owner", "text", "box"}], "fields": {"Reference": {"label_id", "value_id"}, "Amount": {"label_id", "value_id"}}}}}`), `sealed/bg/` (background rasters without text), `sealed/item-proofs.json` (per-item isolated unclipped crop & ink-mask SHA-256 proofs), `sealed/marked/` (human-readable box-overlay audit renders), `sealed/private-seed.json`, `sealed/private-manifest.json`, and `sealed/generate_cohort.py`.

### 2.2 Claim G-Oracle (Raster-Grounded Exhaustiveness & Registration Sensitivity)

**Symbols & conventions.** Let a rendered RGB page have dimensions $W, H \in \mathbb{Z}_{>0}$ (pixels, top-left origin $(0,0)$), background raster $I_{\text{bg}} \in \{0,\dots,255\}^{H\times W\times 3}$ (containing all non-text graphics), and final saved disk PNG raster $I_{\text{final}} \in \{0,\dots,255\}^{H\times W\times 3}$. For each declared printed item $i \in \{1,\dots,M_p\}$, let $I_{\text{bg}+i}$ denote the isolated render of item $i$ alone onto $I_{\text{bg}}$, and let $I^{\text{exp}}_i$ denote an isolated render on an expanded unclipped canvas with $+220\text{ px}$ margins on all sides. Define binary ink masks:
$$M_i(x,y) = \mathbf{1}\!\left[\max_{c\in\{R,G,B\}} |I_{\text{bg}+i}(x,y,c) - I_{\text{bg}}(x,y,c)| > 0\right], \qquad M_{\text{all}}(x,y) = \mathbf{1}\!\left[\max_{c\in\{R,G,B\}} |I_{\text{final}}(x,y,c) - I_{\text{bg}}(x,y,c)| > 0\right].$$
The half-open pixel box $B_i = [x_{i0}, y_{i0}, x_{i1}, y_{i1})$ is bound directly from the tight support of $M_i$:
$$x_{i0} = \min\{x : \exists y,\, M_i(x,y)=1\},\quad x_{i1} = \max\{x : \exists y,\, M_i(x,y)=1\} + 1,$$
and identically for $y_{i0}, y_{i1}$.

**Guarantee G-Oracle.** If `oracle_verifier.verify_cohort` passes in full-proof mode on disk PNG $I_{\text{final}}$ and $I_{\text{bg}}$, then:
1. *(Zero hidden clipped glyphs)* $\forall i:\ (x_{i1}-x_{i0},\, y_{i1}-y_{i0}) = (w^{\text{exp}}_i, h^{\text{exp}}_i)$ and $\sum_{x,y} M_i(x,y) = \sum M^{\text{exp}}_i$.
2. *(Exact pixel integrity & zero occlusion)* $\forall i:\ I_{\text{final}}[y_{i0}:y_{i1}, x_{i0}:x_{i1}] = I_{\text{bg}+i}[y_{i0}:y_{i1}, x_{i0}:x_{i1}]$ bitwise after PNG encode/decode round-trip.
3. *(Zero undeclared visible text & zero overlap)* $M_{\text{all}} = \bigvee_{i=1}^{M_p} M_i$, $\sum M_{\text{all}} = \sum_{i=1}^{M_p} \sum M_i$, undeclared ink pixels $\sum (M_{\text{all}} \wedge \neg \bigcup_i B_i) = 0$, and $B_i \cap B_j = \emptyset$ for all $i \ne j$.
4. *(Registration sensitivity)* Any horizontal/vertical box shift $(\delta_x, \delta_y) \ne (0,0)$ moves at least one edge ink pixel outside the shifted box, immediately creating non-zero exterior bleed (`CLIPPED_INK_BLEED_OUTSIDE_BOX`), non-zero `UNDECLARED_INK_PIXELS`, and a `SWAPPED_MARK_CROP_HASH_MISMATCH`.

**Worked check & counterexamples (observed on CPU).**
- *Sealed cohort observed:* `6/6` pages, `227/227` declared items (`12` labels, `12` values, `70` distractors, `133` content; `17..72` items/page), `0` overlapping pairs, minimum pairwise gap `16 px`, `0` undeclared ink pixels, `227/227` isolated crop/mask SHA-256 proofs verified, minimum WCAG 2.1 contrast `17.399:1` on targets (`15.547:1` across all items), minimum target height at 1024-px global scale `12.463 px`, passing both intrinsic-only and full-proof verifier modes.
- *Adversarial counterexamples verified in [test_wp50_controls.py](test_wp50_controls.py):* wrong field owner (`WRONG_OWNER_OR_ROLE_FOR_FIELD_VALUE`), distractor claiming target owner (`WRONG_OWNER_NON_TARGET_HAS_OWNER`), swapped target boxes (`SWAPPED_MARK_CROP_HASH_MISMATCH`), $+4\text{ px}$ registration shift (fails both intrinsic & proof modes), $+1\text{ px}$ shift (fails full differential proof), extra painted text (`UNDECLARED_INK_PIXELS > 0`), and PNG `tEXt` metadata chunk (`FORBIDDEN_PNG_TEXT_CHUNKS`).

---

## 3. Common Data Interface, Seven Record Roles & Three-Way Parity Chain

### 3.1 Native Record Schema & Seven Non-Train Roles

All native GPU units emit immutable `wp49-raw/2` JSONL records from `Worker.call` (one private `raw.jsonl` per unit), with checkpoints $c \in \{\text{theta0-stock}, \text{fitted}\}$, arms $a \in \{\text{stock}, \text{observe}, \text{duplicate}, \text{repeat}\}$, selector `field-v1` (`MAX_SELECTED = 96`), and 1,536-token cap unchanged.

Every row is partitioned cleanly into one of **seven non-train roles** (`train`/`fit` is absent in WP-0050 and rejected fail-closed):
1. `warmup` (`warm == false` or `phase/label == "warmup"`): excluded from primary/recheck denominators, preserved in audit accounting.
2. `smoke`: diagnostic smoke units, excluded from primary/recheck.
3. `qual_stock`: stock qualification units (`S1/S2/Z`), excluded from primary/recheck.
4. `qual_depth`: depth qualification units (`P/O/D/R/Dfixed`), excluded from primary/recheck.
5. `primary`: the 48 scheduled primary page-arms ($6 \text{ pages} \times 2 \text{ checkpoints} \times 4 \text{ arms}$), giving field denominator $N=12$ and page denominator $m=6$ per `(checkpoint, arm)`.
6. `recheck`: the separate 8-arm recheck of one chosen opaque family (`phase == "recheck"` or `label == "RC"`), **never** replacing any primary row.
7. `recovery`: preserved interrupted/recovery records audited separately without overwriting completed primary rows.

**Role of arms:**
- `stock`: ordinary uninstrumented native decode (efficacy comparator and unhooked wall-time baseline).
- `observe`: instrumented 1-pass state/parity control ($Q=1$); **excluded as an additional efficacy condition**; used strictly to verify `stock == observe` whole-output parity, `observe == duplicate` position-matched committed state parity, and instrumentation timing overhead.
- `duplicate`: compute-matched content-neutral 2-call control ($Q=2, K=0$).
- `repeat`: output-fed final-block repeat treatment ($Q=2, K=1$).

### 3.2 Claim G-Parity (Three-Way Control Chain)

For each checkpoint $c \in \{\text{theta0-stock}, \text{fitted}\}$ and every primary page $p \in \{1,\dots,6\}$, let $T_{c,a}(p)$ be `n_tokens`, $n_{P,c,a}(p)$ be `n_selected`, $C^{\text{phys}}_{c,a}(p)$ be `final_block_calls`, and $\tau_{c,a}(p) = [(k, \text{token\_in}, \text{pos}, \kappa_k)]_{k \in P}$ be the committed layer-11 state trace. Under exact step determinism and Paper I Theorem 2 / Corollary 1, `repeat` efficacy at checkpoint $c$ is admissible **if and only if** all of the following hold across all 6 pages:
1. Whole-output identity: `stock == observe == duplicate` on `(image_sha256, checkpoint_sha256, status, finish_reason, raw_text_sha256, token_ids_sha256, n_tokens)`.
2. Position-matched committed state identity: $\tau_{c,\text{obs}}(p) = \tau_{c,\text{dup}}(p)$ and `committed_state_sha256` equal on every page.
3. Exact physical call identities: $C^{\text{phys}}_{c,\text{obs}}(p) = 1 + T_{c,\text{stock}}(p)$ and $C^{\text{phys}}_{c,\text{dup}}(p) = 1 + T_{c,\text{stock}}(p) + n_{P,c,\text{dup}}(p)$.
4. Controller invariants on `duplicate`: `branch_equal_all = true`, `raw_winner_equal_all = true` (when $n_P > 0$), `one_entry_per_position = true`, `alias_restored_all = true`, `calls_identity = true`, `rollbacks == 0`.
5. Non-vacuity: $\sum_{p=1}^{6} n_{P,c,\text{dup}}(p) > 0$.

*Falsifier:* Any mismatch in (1)–(4) refutes the implementation premises for checkpoint $c$ and marks `repeat` efficacy at checkpoint $c$ **inadmissible** (while keeping `theta0-stock::stock` vs `fitted::stock` independently admissible). Zero total selections marks `repeat` vacuous and inadmissible.

---

## 4. Coordinate Conversion, Truth-Blind Geometry & Merge / Tie Safeguards

### 4.1 Unit Conversion From Normalized Baidu Coordinates to Source Pixels

Upstream Baidu Unlimited-OCR-2 (`modeling_unlimitedocr.py`, pinned revision `04809669`, lines 161–165) decodes normalized integer bounding boxes $b^{\text{norm}}_e = [u_0, v_0, u_1, v_1]$ onto source page dimensions $(W, H)$ via divisor $S = 999$:
$$B_e = \left[\min\!\left(W, \frac{u_0}{999} W\right),\ \min\!\left(H, \frac{v_0}{999} H\right),\ \min\!\left(W, \frac{u_1}{999} W\right),\ \min\!\left(H, \frac{v_1}{999} H\right)\right].$$

Each parsed emitted block $e$ receives an explicit `box_status`:
- `valid`: 4 integers satisfying $0 \le u_0 < u_1 \le 1000$ and $0 \le v_0 < v_1 \le 1000$ (allowing `1000` clamped to $W/H$).
- `nonnumeric_or_malformed`: bracket present but fails integer 4-tuple parse.
- `out_of_range`: integer outside $[0, 1000]$.
- `degenerate`: $u_1 \le u_0$ or $v_1 \le v_0$.
- `absent`: plain/orphan/unboxed text without native box coordinates.

Only `valid` blocks participate in geometric alignment; absent/invalid blocks are counted explicitly and never guessed by literal equality.

### 4.2 Precommitted Geometric Alignment & Safeguards

For any truth item $t \in \mathcal{T}_p$ with pixel box $B_t$ (area $A_t > 0$) and valid emitted block $e$ with pixel box $B_e$ (area $A_e > 0$), let $A_{\cap}(t, e) = \operatorname{Area}(B_t \cap B_e)$ and define:
$$\operatorname{IoU}(t, e) = \frac{A_{\cap}(t, e)}{A_t + A_e - A_{\cap}(t, e)},\qquad \operatorname{Cov}_T(t, e) = \frac{A_{\cap}(t, e)}{A_t},\qquad \operatorname{Prec}_E(t, e) = \frac{A_{\cap}(t, e)}{A_e}.$$

**Frozen thresholds (`GEO_PARAMS` in [wp50_scorer.py](wp50_scorer.py)):**
$$\tau_{\text{iou}} = 0.30,\quad \tau_{\text{cov}} = 0.60,\quad \tau_{\text{prec}} = 0.25,\quad \tau_{\text{merge\_cov}} = 0.35,\quad \tau_{\text{merge\_iou}} = 0.20,\quad \varepsilon_{\text{tie}} = 0.05,\quad \tau_{\text{tie\_min}} = 0.10.$$

1. **Merge / union detection:** Define the hit set of emitted block $e$ as
   $$T_{\text{hit}}(e) = \{t \in \mathcal{T}_p : \operatorname{Cov}_T(t, e) \ge 0.35 \ \vee\ \operatorname{IoU}(t, e) \ge 0.20\}.$$
   Block $e$ is a **multi-item merge/union** iff $|T_{\text{hit}}(e)| \ge 2$.
2. **Reverse item-side spatial tie:** If $|T_{\text{hit}}(e)| \le 1$, sort items by $\operatorname{IoU}(t, e)$ descending; if $\operatorname{IoU}_{(1)} \ge 0.10$ and $\operatorname{IoU}_{(1)} - \operatorname{IoU}_{(2)} \le 0.05$, mark $e$ as an **ambiguous item-tied block**.
3. **Single-cell candidate overlap gate:** A non-merged, non-tied valid block $e$ is eligible for item $t$ iff
   $$\operatorname{IoU}(t, e) \ge 0.30 \quad \vee\quad \big(\operatorname{Cov}_T(t, e) \ge 0.60 \ \wedge\ \operatorname{Prec}_E(t, e) \ge 0.25\big).$$
4. **Unique single-cell adjudication for item $t$:** Let $E_{\text{elig}}(t)$ be single-cell eligible blocks, $E_{\text{merge}}(t)$ merged blocks with $t \in T_{\text{hit}}(e)$, and $E_{\text{tie}}(t)$ item-tied blocks touching $t$.
   - $|E_{\text{elig}}(t)| = 1$ and $E_{\text{merge}}(t) = E_{\text{tie}}(t) = \emptyset$: **unique single-cell match** $e^*$. Apply frozen WP-0049 literal normalization $\nu$ (`wp49_v1_0.normalize_literal`): $\nu(e^*.\text{text}) = \nu(t.\text{text}) \Rightarrow \text{L\_EXACT}$; empty $\Rightarrow \text{L\_EMPTY}$; else $\text{L\_WRONG}$.
   - $|E_{\text{elig}}(t)| \ge 2$: if top-two IoU gap $\le 0.05 \Rightarrow \text{ambiguous\_spatial\_tie}$; else $\text{duplicate\_emitted\_box}$.
   - $|E_{\text{elig}}(t)| = 1$ with non-empty $E_{\text{merge}}(t) \cup E_{\text{tie}}(t)$: `duplicate_with_merged_overlap`.
   - $E_{\text{elig}}(t) = \emptyset$ and $E_{\text{tie}}(t) \ne \emptyset$: `ambiguous_spatial_tie`.
   - $E_{\text{elig}}(t) = \emptyset$ and $E_{\text{merge}}(t) \ne \emptyset$: `merged_multi_item` (`merged_table_container` if HTML table else `merged_text_block`).
   - Otherwise: `unlocated_no_valid_box` if page has 0 valid blocks, else `omitted_or_unlocated`.

### 4.3 Claim G-Geo (No Cross-Location Credit, Union Separation & Worked Examples)

**Guarantee G-Geo.** (i) Any literal emitted strictly outside $B_t$ has $A_\cap(t, e) = 0 \implies \operatorname{IoU} = \operatorname{Cov}_T = 0$, so $e \notin E_{\text{elig}}(t)$ and earns **zero** local-reading credit (recorded solely as non-credit diagnostic `literal_emitted_elsewhere_diagnostic`). (ii) Any emitted block covering $\ge 2$ items (such as merged `Reference: 0417` or an HTML `<table>`) has $|T_{\text{hit}}(e)| \ge 2$ and is excluded from $E_{\text{elig}}(t)$, so a union can never be promoted to a single marked cell. (iii) Every box decision depends strictly on $(B_t, B_e)$ and never reads `t.text` or `e.text`.

**Worked numerical examples (exact):**
1. *Normal padded OCR box on 4-digit cell:* $B_t = [340, 200, 460, 240]$ ($120\times 40 = 4{,}800\ \text{px}^2$), OCR box $B_e = [330, 186, 470, 254]$ ($140\times 68 = 9{,}520\ \text{px}^2$). $A_\cap = 4{,}800 \implies \operatorname{IoU} = 0.5042 \ge 0.30$, $\operatorname{Cov}_T = 1.00$, $\operatorname{Prec}_E = 0.5042 \implies$ **single-cell eligible**.
2. *Short 1-digit cell:* $B_t$ ($24\times 36 = 864\ \text{px}^2$), $B_e$ ($44\times 52 = 2{,}288\ \text{px}^2$). $\operatorname{IoU} = 0.3776 \ge 0.30$, $\operatorname{Cov}_T = 1.00$, $\operatorname{Prec}_E = 0.3776 \implies$ **single-cell eligible**.
3. *Merged label + value block (`Reference: 0417`):* $B_{\text{lbl}} = [100,200,270,240]$, $B_{\text{val}} = [340,200,440,240]$, merged $B_e = [100,200,440,240]$. $\operatorname{Cov}_T(\text{lbl}, e) = 1.0 \ge 0.35$ and $\operatorname{Cov}_T(\text{val}, e) = 1.0 \ge 0.35 \implies |T_{\text{hit}}(e)| = 2 \implies$ **`merged_multi_item`** (NOT single-cell!).
4. *Symmetric reverse spatial tie:* $B_1 = [300,200,400,240]$, $B_2 = [410,200,510,240]$ ($10\text{ px}$ gap), emitted $B_e = [375,200,435,240]$ ($60\times 40 = 2{,}400$). $A_\cap(1,e) = A_\cap(2,e) = 25\times 40 = 1{,}000 \implies \operatorname{IoU}(1,e) = \operatorname{IoU}(2,e) = 1000 / 5400 = 0.1852 \ge 0.10$, $|\Delta\operatorname{IoU}| = 0 \le 0.05 \implies$ **`ambiguous_spatial_tie`**.

---

## 5. Frozen End-to-End Selection Rule & Value-Blind Provenance

End-to-end field extraction directly imports the immutable prior WP-0049 authority (`docs/reviews/WP-0049/scorer_v1_1.py` + `scorer.py`, no copied implementation). `extract_fields_v1_1_with_provenance` executes the exact imported primitives, retains the chosen `Sighting.target_key` and enclosing `NativeBlock` index, and **asserts exact equality** on `(decision, extracted, reason, sighting_count, mechanisms)` against `wp49_v1_1.extract_fields_v1_1(raw_text)` on every call.

When the selector posts a value from native block $e_{\text{sel}}$, `classify_selected_provenance` maps $B_{e_{\text{sel}}}$ geometrically against $\mathcal{T}_p$ (never consulting literal text equality):

| Provenance Class | Single Cell? | Wrong Owner? | Meaning |
|---|:---:|:---:|---|
| `exact_target_value_cell` | Yes | No | Unique single marked cell matching `fields[fld].value_id` |
| `wrong_owner_own_label_cell` | Yes | **Yes** | Bound to the field's own label cell |
| `wrong_owner_other_target_field` | Yes | **Yes** | Bound to the other target field's cell (`Reference` $\leftrightarrow$ `Amount`) |
| `wrong_owner_distractor` | Yes | **Yes** | Bound to a distractor cell |
| `wrong_owner_content` | Yes | **Yes** | Bound to an unrelated content cell |
| `wrong_owner_union_excludes_target` | No (Union) | **Yes** | Multi-item union/table that does not even cover `value_id` |
| `union_same_field_label_and_value` | No (Union) | No | Merged inline/stacked block spanning `{label_id, value_id}` |
| `union_table_container_includes_target` | No (Union) | No | Enclosing `<table>` container box covering `value_id` (cannot certify single cell) |
| `union_multi_item_includes_target` | No (Union) | No | Non-table multi-item merge covering `value_id` plus other items |
| `unknown_unboxed_or_invalid_box` | No | No (Unknown) | Posted from unboxed text or invalid/nonnumeric native box |
| `ambiguous_spatial_tie` | No | No (Tie) | Evidence box tied across items within $\varepsilon_{\text{tie}} = 0.05$ |
| `unknown_unmatched_region` | No | No (Unknown) | Evidence box overlaps no truth item above gate |

**Claim G-Sel (Provenance Value-Blindness).** Provenance is a pure function of `(raw_text, {B_t}, W, H)` independent of `{t.text}`. Swapping truth literals across items leaves `provenance_class` and `matched_item_ids` invariant (verified in `test_multilabel_cooccurrence_and_provenance_value_blindness`). Combined with WP-0049 outcome (`C/X/A/Fl`), this yields exact located end-to-end outcomes: `C_CELL` (exact literal *and* exact target value cell), `C_UNION`, `C_UNPROVENANCED`, `X_WRONG_OWNER_SAME_LITERAL` (same literal at wrong owner — zero located credit and counted as wrong-owner harm!), `X_WRONG_OWNER`, `X_SAME_LOCATION_MISREAD`, `X_UNION_OR_UNKNOWN`, `A`, `Fl`.

---

## 6. Termination, Content Fractions, Capped Prefixes & Multi-Label Transitions

### 6.1 Authoritative vs Diagnostic Separation

- **Clean native stop (`status == "ok"` and `finish_reason == "stop"` and non-empty `raw_text`):** authoritative located alignment, content completeness fractions ($F_{\text{geo}}, F_{\text{merged}}, F_{\text{lit\_exact}}, F_{\text{omit}}$ across all $M_p$ items and per role), `clean_stop_with_omitted_visible_content` flag (`O_vis(p) > 0`), and end-to-end outcomes are evaluated directly.
- **Capped length (`finish_reason == "length"` or `status == "length"`):** authoritative outcomes remain strictly `Fl` / `unobservable_capped_length` on every assigned field in the primary denominator. Observed prefix geometry, items, and selector bindings are recorded **exclusively** inside `capped_prefix_diagnostic` (never added to authoritative `C` or `L_EXACT`).
- **Halted / error / empty / missing:** authoritative `Fl` / `unobservable_<term>`, remaining in the full $m=6, N=12$ denominator.

### 6.2 Strict Gate for `corrected_misread_same_location` & Multi-Label Co-Occurrence

For any paired contrast `(arm_a -> arm_b)` on `(page p, field fld)`, `classify_field_transition` emits a **multi-label boolean event set** allowing co-occurrence:
- **`corrected_misread_same_location`** is `True` **iff** BOTH decodes cleanly stopped natively (`clean_native_stop`) AND the target value cell went from `L_WRONG` (non-empty wrong actual literal at that unique single marked cell) to `L_EXACT` at that exact same cell.
- Explicitly separated co-occurring events: `regressed_misread_same_location`, `same_location_wrong_to_different_wrong`, `newly_present_after_clean_stop`, `newly_present_exact_after_clean_stop`, `newly_omitted_after_clean_stop`, `recovered_from_truncation_cap` (with 4 diagnostic prefix sub-classes: `capped_prefix_already_had_target_exact`, `capped_prefix_had_target_wrong`, `addition_after_truncation_missing_in_prefix`, `capped_prefix_<other>`), `newly_capped_truncation`, `newly_wrong_owner_selected_bind`, `repaired_wrong_owner_selected_bind`, `changed_ownership_evidence`, `pairing_or_merge_ambiguity_transition`, `end_to_end_new_wrong_wp49`, `end_to_end_new_wrong_located`, and `residual_unknown`.

---

## 7. Immutable 4-Tier Recheck Selection Rule & 8-Arm Comparison

After the 48 primary page-arms are globally frozen, `select_recheck_page` selects exactly one opaque `page_id` from the frozen `pages.json` order $(p_1, \dots, p_6)$ under this immutable priority (evaluating `duplicate -> repeat` across both checkpoints `theta0-stock` and `fitted`, choosing the **first** qualifying page in frozen order within the highest triggered tier):

1. **`P1_same_location_wrong_to_correct`:** any target field with `corrected_misread_same_location == True` (both decodes cleanly stopped).
2. **`P2_newly_wrong_owner_selected_bind`:** any target field with `newly_wrong_owner_selected_bind == True` (`repeat` stopped natively and newly bound a wrong-owner region).
3. **`P3_capped_to_stopped_page`:** page transitioned `capped_length -> clean_native_stop` between `duplicate` and `repeat`.
4. **`P4_fallback_first_family`:** first opaque family $p_1$ in frozen `pages.json` order.

Only opaque choice metadata (`selected_page_id`, `selected_ordinal_1based`, `priority_rank`, `priority_code`, `qualifying_checkpoints`, `qualifying_fields`, `replaces_primary: false`) is returned to the coordinator. The coordinator reruns all **8 arms** (`{theta0-stock, fitted} x {stock, observe, duplicate, repeat}`) on that one page; `compare_recheck_8arms` compares full token ID sequences (and exact first differing index if any), raw text hashes, termination states, located/end-to-end codes, provenance, selected committed state traces, calls, and timings. Recheck rows **never** replace or alter primary rows.

---

## 8. Performance Hypotheses, Decision Table, Falsifiers, Workload & Finite-Sample Math

### 8.1 Primary Contrasts, Workload & Finite-Sample Uncertainty (`m=6`, `N=12`)

Required paired contrasts on the identical 6 families / 12 fields:
1. `theta0_stock_vs_fitted_stock` (`theta0-stock::stock -> fitted::stock`)
2. `theta0_stock_vs_duplicate` (`theta0-stock::stock -> theta0-stock::duplicate`) + `observe` parity control
3. `fitted_stock_vs_duplicate` (`fitted::stock -> fitted::duplicate`) + `observe` parity control
4. `theta0_duplicate_vs_repeat` (`theta0-stock::duplicate -> theta0-stock::repeat`)
5. `fitted_duplicate_vs_repeat` (`fitted::duplicate -> fitted::repeat`)
6. `theta0_stock_vs_fitted_repeat` (`theta0-stock::stock -> fitted::repeat`)

**Workload accounting (reported for every arm separately, warm-ups excluded from arm medians):** output tokens $T_r$, selected positions $n_{P,r}$, physical final-block calls $1 + T_r + n_{P,r}\mathbf{1}[r \in \{\text{dup}, \text{rep}\}]$, total decoder block evaluations $L T_r + n_{P,r}\mathbf{1}[r \in \{\text{dup}, \text{rep}\}]$ ($L=12$), uninstrumented ordinary `stock` synchronized wall time vs `observe` instrumentation overhead (`bookkeeping_s`), and peak PyTorch allocated/reserved bytes.

**Exact fixed-sample limits ($m=6$ families, $N=12$ fields, $\alpha=0.05$):**
- Distribution-free Hoeffding 95% half-width for pairwise contrasts ($\Lambda = 2$): $2\sqrt{\ln(40)/12} = 1.1089$ (**vacuous**, exceeding $[-1, 1]$).
- Exact family-level Clopper-Pearson 95% upper bound on new-wrong risk $\pi_{\text{new}}$: even `0/6` families gives $\pi_{\text{new}} \le 1 - 0.05^{1/6} = 0.3930$ (`39.3%`); `1/6` gives `58.18%`.
- Minimum attainable two-sided family sign-flip $p$-value ($2^6 = 64$ sign assignments): $2/64 = 0.03125$.
- Consequently, all primary contrasts are interpreted first as **exact deterministic finite-design facts** on these 6 synthetic designs (with LOFO `[min, max]` ranges), never as population deployment certification.

### 8.2 Explicit Preregistered Decision Table & Falsifiers

| Hypothesis / Gate | Comparator $\to$ Treatment | Unit / Denom | Primary Metrics & Failure/Abstention Rule | Decision Table | Concrete Falsifier |
|---|---|---|---|---|---|
| **H-parity($c$)** (`stock == obs == dup`) | `stock` vs `observe` vs `duplicate` at $c \in \{\theta_0, \theta_S\}$ | 6 pages | Exact text/token/status/finish equality, exact committed trace `obs == dup`, exact call increment, controller invariants, $\sum n_P > 0$ | **PASS:** all 6 pages exact & $\sum n_P > 0$ $\Rightarrow$ `repeat` at $c$ admissible. **FAIL:** any mismatch or $\sum n_P = 0$ $\Rightarrow$ `repeat` efficacy at $c$ inadmissible/withheld. | Any single byte/token/state/call mismatch or rollback $>0$ on `duplicate`. |
| **H-fit** (stock fitting) | `theta0-stock::stock` $\to$ `fitted::stock` | 12 fields / 6 pages | WP-0049 `C/X/A/Fl`, located `C_CELL`, single-cell `L_EXACT`, clean stops, content $F_{\text{geo}}/F_{\text{lit}}$, new wrongs (`X` & wrong-owner), token/wall cost | **Favorable:** net gain $>0$ AND `0` new wrongs (WP-0049 & located). **Null/Mixed:** net $=0$ or gains offset by new wrongs. **Unfavorable:** net $<0$ or any new wrong. | Any new wrong posting (`->X` or `->wrong_owner`) refutes no-harm; net $\le 0$ refutes net gain here. |
| **H-rep($c$)** (repeat effect) | `duplicate` $\to$ `repeat` at $c \in \{\theta_0, \theta_S\}$ | 12 fields / 6 pages (if H-parity($c$) passes) | Same as H-fit, plus multi-label mechanism counts (`corrected_misread_same_location`, `recovered_from_truncation_cap`, `newly_wrong_owner_selected_bind`, `newly_present_after_clean_stop`, token/call deltas) | **Same-location reading gain:** `corrected_misread_same_location > regressed_misread_same_location` with `0` new wrongs. **Termination-only recovery:** gains occur solely via `recovered_from_truncation_cap` with `0` same-location misread corrections. **Harm signal:** any `newly_wrong_owner_selected_bind > 0`, `regressed_misread_same_location > 0`, or new `X`. | Parity failure invalidates claim; `corrected_misread_same_location == 0` refutes same-location reading improvement; any new wrong-owner or misread regression refutes safety. |
| **H-ref-vs-fitrep** | `theta0-stock::stock` $\to$ `fitted::repeat` | 12 fields / 6 pages | Combined accuracy (`C`, `C_CELL`, `L_EXACT`), clean stops, content completeness, new wrongs, total tokens & wall time | **Beats reference:** `fitted::repeat` strictly exceeds `theta0-stock::stock` with `0` new wrongs (WP-0049 & located). **Does not beat reference:** equal or lower exactness, or any new wrong. | Any regression vs `theta0-stock::stock` or any new wrong posting refutes superiority over stock reference. |
| **H-obs-overhead** | `stock` vs `observe` at each $c$ | 6 pages | Wall-time delta `observe.wall_s - stock.wall_s` and `bookkeeping_s` (excluded from efficacy!) | Quantifies pure hook/digest instrumentation cost separately from uninstrumented stock baseline. | `observe != stock` on tokens/text falsifies observer neutrality (`D0`). |
| **H-recheck** | Primary vs 8-arm recheck on 1 opaque page | 8 arms on 1 page | Exact token sequence, status/finish, located/end-to-end codes, provenance, and selected committed state trace equality | **Reproduced:** 8/8 arms match bit-for-bit on sequences, codes, and traces. **Nondeterministic/diverged:** exact arm and first differing token/trace reported; primary rows never replaced. | Any token or committed-state mismatch refutes strict call-to-call determinism on that hardware unit. |

---

## 9. Permanent Scope Boundary & Current Status Separation

**Permanent scope limitation (no customer/camera inference).** These six families are custodian-authored synthetic English digital raster designs executed locally on one RTX 5070 Ti stack. There is a **permanent absence of real camera scans, noisy photography, or customer production ledger measurements** in WP-0050. No observed outcome (positive, null, or negative) supports generalization to customer populations, causal mechanistic theory outside these six designs, architecture promotion, or product deployment.

**Explicit separation of actual work, constructed checks, conditional gates & unavailable results (as of this pre-execution freeze):**
- **Observed actual CPU work (verified):**
  - 6 fresh opaque sealed pages generated & committed (`opaque_freeze_sha256 = 67e4982e110003be56a3d59756b47f03a1cbe71af5aba9a83c0c9ef8242c679f`, `227` declared items, `0` overlaps, `0` undeclared ink pixels, `227/227` crop/mask proofs verified, `min_wcag_target = 17.399`, `min_target_h_at_1024 = 12.463 px`).
  - Independent private quantized-999 perfect round-trip check passed `227/227` `L_EXACT` and `12/12` `C_CELL` with `0` leaks across `5,210` non-hash string leaves (`sealed-roundtrip-check.json`, private).
  - Public `sealed-commitments.json` passed zero-leak redaction audit (`194` protected literals checked across `121` non-hash leaves, `0` leaks, `currency_symbol_found = false`).
- **Constructed SAFE CPU controls (verified):** 14 unit tests in [test_wp50_controls.py](test_wp50_controls.py) passing cleanly in `< 1 s`, covering all 7 preregistered negative controls (`NC1–NC7`), 8 adversarial oracle verifier mutations (wrong owner, swapped marks, $+4\text{ px}$ & $+1\text{ px}$ registration shifts, undeclared ink, PNG `tEXt` chunk), multi-label co-occurrence, value-blind provenance invariance, three-way parity pass/defects, seven-role separation (`train` rejected), 48-row primary scoring, immutable 4-tier recheck priority (`P1 > P2 > P3 > P4`), 8-arm recheck divergence detection, CLI invocation, and leak audit.
- **Conditional:** Repeat efficacy contrasts remain strictly conditional on observed native three-way parity (`H-parity`) and coordinator lease admission.
- **Unavailable / unmeasured:** All 48 primary native GPU decodes, all 8 recheck GPU decodes, all warm-ups/qualifications, native token counts/timings/VRAM peaks, and the WP-0050 author (`eld-owner-probe` / Claude) source code and supervisor — **zero native GPU runs executed and zero WP-0050 author candidate code inspected during this turn**.

---

## 10. Author-Independent Ready-for-Source-Review Statement

`eld-rd-reviewer` (Gemini 4 Neon, extra-high effort requested) attests that this preregistration, mathematical specification, independent raster-grounded oracle verifier, independent located-field scorer, SAFE CPU control suite, and sealed six-family cohort (`opaque_freeze_sha256 = 67e4982e110003be56a3d59756b47f03a1cbe71af5aba9a83c0c9ef8242c679f`) were derived, implemented, and verified **completely independently before reading any WP-0050 author candidate source or observing any native output**. Blind inputs reside solely at `%USERPROFILE%/eLedgerCare-Speed/WP-0050/sealed/input` (`pages.json` + 6 RGB PNGs), private truth/oracle assets remain isolated under `%USERPROFILE%/eLedgerCare-Speed/WP-0050/sealed`, and `eld-rd-reviewer` is now **ready for exact WP-0050 author candidate source and supervisor review** once released by the coordinator.
