# WP-0049 Independent Blind Scorer v1.1 & Native `wp49-raw/1` Adapter (Pre-Inference Freeze)

- **Owner:** `eld-rd-reviewer` (non-author & held-out custodian; Gemini 4 Neon, extra-high effort)
- **Immutability & custody:** Pre-exposure `v1.0` ([scorer.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer.py), SHA-256 `b420b69eef2c0cad948f450e98d1c2455b405585bee56dc6141d56f7b50b3b3d`, commit `aa61ce8ab40c617306d8bf9fedb9813118218362`) and [test_scorer.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/test_scorer.py) (`35/35`) are **completely untouched**.
- **Separately versioned candidate:** [scorer_v1_1.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer_v1_1.py) (SHA-256 `e5256619139fe09c8911b3d5369e48a99bd3504ddab76b17923e7adc8833fbd2`), [test_scorer_v1_1.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/test_scorer_v1_1.py), and [scorer-v1_1-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer-v1_1-checks.json).
- **Zero held-out tuning:** Frozen strictly BEFORE any held-out inference exists, using only general OCR geometry, public development targets (`fixtures.py` `T1–T4` / `V1–V2` rendered in memory), and independently constructed synthetic controls. Zero held-out PNGs or `sealed/truth.json` were opened.

---

## 1. Exact Changes Over Immutable `v1.0`

`scorer_v1_1.py` imports `v1.0`'s normalization `nu(s)`, HTML table parser, Markdown table parser, inline segment parser, outcome classifier (`C/X/A/Fl`), and statistical functions (`hoeffding_half_width`, `clopper_pearson_upper`, `exact_one_sided_sign_test_p`, `compare_pair`, `compute_interaction`) verbatim. Only two modules are revised:

1. **Native `<BLOCK>...<FORK>` / `<|ref|><|det|>` spatial binding (`_resolve_block_spatial_v1_1`):**
   - **Height-scaled vertical window & non-spanning guard:** vertical neighbor distance scales with label height `lh` (`min(65, max(28, round(3.2 * lh)))`) and rejects wide banners/footers extending past `vr.x1 + 15`. Fixes false vertical competition from distant footers (e.g., `T3-p0` footer `6.2 * lh` below and spanning across the value column).
   - **Tightened horizontal window & column-jump guard:** right neighbor distance capped at `280` (down from `400`), and any candidate at `r_gap > 180` that belongs to an aligned peer column with its own closer right neighbor (`< 0.75 * r_gap`) is rejected so blank value slots abstain (`label_without_value`) instead of jumping across the gutter to steal the right-hand column's label.
   - **Structural column-role disambiguation (Rules S1–S5, zero truth lookup, zero target-format regexes):**
     - **S1 (Horizontal KV table $\to$ right):** binds `vr` when `vb` has an aligned right neighbor in `vr`'s column, `vb` has no digits, and either `(lbl, vr)` sits in a contiguous $\ge 3$-row pure-key-left / digit-bearing-right stack (so even corrupted alphabetic values like `"N/A"` bind right as Critical Wrong `X`!) OR `vr` contains a digit.
     - **S2 (Vertical header strip / stacked card $\to$ below):** binds `vb` when `vr` has no digit, `vb` has a digit, and it is not a $\ge 3$-row horizontal KV stack, subject to a **multi-row vertical column guard** (`ambiguous_multi_row_column` abstention when 2+ uniform-pitch data rows sit below the header).
     - **S3 / S4:** explicit colon key (`r_gap <= 220`, `b_gap > 1.2 * lh`) $\to$ right; tight stacked card (`b_gap <= max(14, round(1.3 * lh))`, `x_align <= 30`, `r_gap >= 160`, `vb` unpaired) $\to$ below.
     - **S5 (Unresolved ambiguity $\to$ explicit abstain):** symmetric 2×2 grids (numeric or text) abstain as `ambiguous_spatial_pair`.
   - **Preserved strict invariants:** duplicate labels — **including repeated identical values** — strictly abstain (`duplicate_label`); cross-field shared-value collisions abstain (`shared_value_collision`); values to the left of a label never bind; zero fuzzy editing.
2. **Lossless `wp49-raw/1` native schema adapter & non-vacuous parity gate (`adapt_native_raw_record`, `check_duplicate_parity_v1_1`):**
   - Natively ingests both `wp49-raw/1` (`raw.jsonl` + optional `--worker-json` for `load.cold_load_s`) and `wp49-page-prediction/1`.
   - Excludes `warm == false` rows as `"warmup"` (`warmups_excluded`), maps `status="length"` / `finish_reason="length"` and `status="error"` / empty text to **`Fl`** retained in the full denominator `N`, verifies `raw_text_sha256` & `token_ids_sha256`, and auto-detects `"theta0-stock"` / `"fitted"` checkpoint names while honoring explicit CLI overrides.
   - Enforces non-vacuous F1 duplicate parity (`total_selected > 0` required for `repeat_efficacy_admissible`), checks exact `branch0 == committed` digests, `branch_equal_all`, `one_entry_per_position`, `alias_restored_all`, `calls_identity`, `rollbacks == 0`, and supports direct `observe` committed-state linkage on dev parity runs (`duplicate_vs_observe_stock`) while explicitly flagging `branch0_vs_committed_only_requires_dev_D2` on held-out native runs.

---

## 2. Original (`v1.0`) vs Revised (`v1.1`) vs Author Scorer on Public Dev/Val Targets (44 Fields)

Evaluated on all 22 public development/validation target transcripts (`fixtures.py` rendered purely in memory; 16 train / 6 val = 44 assigned fields; zero `author/` or `sealed/` access):

| Scorer | Total (44 fields) | Train (32 fields) | Val (12 fields) | `T1` (8) | `T2` (8) | `T3` (8) | `T4` (8) | `V1` (6) | `V2` (6) |
|---|---|---|---|---|---|---|---|---|---|
| **Frozen `v1.0`** (`scorer.py`, untouched) | **31 C, 10 X, 3 A, 0 Fl** | 20 C, 10 X, 2 A | 11 C, 0 X, 1 A | 8 C | 1 C, 6 X, 1 A | 7 C, 1 A | 4 C, 4 X | 6 C | 5 C, 1 A |
| **Revised `v1.1`** (`scorer_v1_1.py`) | **44 C, 0 X, 0 A, 0 Fl** | 32 C, 0 X, 0 A | 12 C, 0 X, 0 A | 8 C | 8 C | 8 C | 8 C | 6 C | 6 C |
| **Author scorer** (`operational-r3/scorer.py`) | **44 C, 0 X, 0 A, 0 Fl** | 32 C, 0 X, 0 A | 12 C, 0 X, 0 A | 8 C | 8 C | 8 C | 8 C | 6 C | 6 C |

**Preserved `v1.0` dev counterexamples (all 13 resolved in `v1.1`, preserved in `scorer-v1_1-checks.json`):**
- **10 false `block_spatial_below` wrong posts (`X`) in `v1.0`:** `T2-p0` (Ref, Amt), `T2-p1` (Ref), `T2-p2` (Amt), `T2-p3` (Ref, Amt), `T4-p0` (Amt), `T4-p2` (Ref), `T4-p3` (Ref, Amt) — colon-less 2-column horizontal rows where `r_gap >= 100` caused `v1.0` to bind the next row's distractor label below. Resolved cleanly by Rule S1 (`block_spatial_right`).
- **3 false `ambiguous_spatial_pair` abstentions (`A`) in `v1.0`:** `T2-p1` (Amt), `T3-p0` (Amt, `r_gap=128` vs footer `b_gap=68`), `V2-p1` (Amt). Resolved cleanly by height-scaled vertical window + non-spanning guard + Rule S1/S3 (`block_spatial_right`).

**Preserved deliberate policy disagreement vs author scorer:**
- On `"Reference: 0123\nReference: 0123\nAmount: $45.67"` (and HTML table / `<BLOCK>` equivalents): **`v1.0` = `abstain`**, **`v1.1` = `abstain`** (`duplicate_label`), **`author_scorer` = `posted`**. Both reviewer scorers strictly refuse to post duplicated target labels even when identical.

---

## 3. Verification Summary (All CPU-Only, Zero Held-Out Access)

- Original `docs/reviews/WP-0049/test_scorer.py` (`v1.0` untouched): **`35/35` OK**.
- Revised `docs/reviews/WP-0049/test_scorer_v1_1.py --emit-checks`: **`19/19` test methods PASS**, covering:
  - All **`35/35`** original `v1.0` public controls executed through `v1.1` (zero regressions),
  - **`18`** new adversarial controls: 2-col colon-less KV, corrupted `"N/A"`/`"PENDING"` values in colon-less KV bound as `X`, wide-gap last row above footer, 2-row header strip, 2×2 stacked card grid, multi-row vertical column abstention, symmetric numeric/text 2×2 abstention, missing-value column-jump guard, value-to-left non-binding, repeated identical duplicate labels (plain/HTML/`<BLOCK>`), shared-value collision, `<|ref|><|det|>` & single-column stacked layouts, `wp49-raw/1` end-to-end scoring with warm-up exclusion + `worker.json` `cold_load_s` + `length`/`error`/empty-text $\to$ `Fl`, vacuous `n_selected == 0` parity rejection, 6 injected controller parity defects, and dev `observe` committed-state parity pass/tamper-fail.
