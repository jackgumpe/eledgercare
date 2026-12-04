# WP-0049 Public Blind Inference Interface & Scoring Contract

- **Owner:** `eld-rd-reviewer` (independent non-author and held-out custodian; Gemini 4 Neon, extra-high effort requested)
- **Branch / Base:** `review/wp-0049-fit-depth` from base `f5087544066ebc8f7aeb327772b357ade29b065e` (reservation `424e295074ca149b2898b214366769f0444343a4`)
- **Executable implementation:** [scorer.py](scorer.py) · **Synthetic controls:** [test_scorer.py](test_scorer.py) · **Public sealed commitments:** [sealed-commitments.json](sealed-commitments.json)

## 1. Shared Task Vocabulary & Field Identifiers

Every evaluation page is an English synthetic transaction document rendered as an RGB raster PNG containing two explicitly labelled literal target fields:

| Field ID | Printed literal domain | Exactness rule |
| --- | --- | --- |
| `Reference` | One 4-digit string (`^[0-9]{4}$`), including leading zeros (e.g. `0042`, `0719`) | Literal exact string equality after normalization $\nu$; leading zeros must be preserved verbatim. |
| `Amount` | One literal dollar value with leading `$` and exact two decimals (e.g. `$28.50`, `$450.00`) | Literal exact string equality after normalization $\nu$; `$`, digits, `.`, and trailing zeros must be preserved verbatim. |

Distractor text on any page must not duplicate the target labels `Reference` or `Amount`.

## 2. Blind Input Directory Schema (`wp49-blind-pages/1`)

An inference runner receives **only** a blind input directory `<input_dir>` containing:

1. `<input_dir>/pages.json`:
```json
{
  "schema": "wp49-blind-pages/1",
  "pages": [
    {"id": "hp_<12-hex>", "image": "hp_<12-hex>.png"}
  ]
}
```
2. `<input_dir>/<image>` — RGB raster PNG files with zero text metadata chunks (`tEXt`/`zTXt`/`iTXt` absent).

**Invariants enforced before blind release:**
- Each `image` is strictly a relative PNG basename inside `<input_dir>` (no directory components or path traversal).
- Each `id` is an opaque random identifier carrying zero information about answers, layout family, or ordering.
- Zero labels, truth values, coordinates, or family metadata appear in `<input_dir>` or `pages.json`.
- `truth.json` resides strictly outside `<input_dir>` and is read only by the independent scorer after predictions are frozen.

## 3. Raw Page Output JSONL Schema (`wp49-page-prediction/1`)

Each line of a frozen `predictions.jsonl` file is one UTF-8 JSON object (`allow_nan=false`) representing one whole-page free-running greedy decode of one `(page_id, checkpoint, arm, phase)` tuple:

```json
{
  "schema": "wp49-page-prediction/1",
  "page_id": "hp_33b72c98812c",
  "image_sha256": "<64-hex SHA-256 of exact input PNG bytes read>",
  "checkpoint": "theta_0_frozen",
  "checkpoint_receipt_sha256": "<64-hex SHA-256 of frozen checkpoint/adapter receipt JSON>",
  "arm": "stock",
  "phase": "heldout",
  "status": "ok",
  "finish_reason": "stop",
  "raw_text": "<exact decoded native output with skip_special_tokens=False, EOS stripped>",
  "raw_text_sha256": "<64-hex SHA-256 of UTF-8 raw_text, or null when raw_text is null>",
  "token_ids_sha256": "<64-hex SHA-256 of canonical JSON token_ids list, or null on failure>",
  "prompt_token_count": 304,
  "output_token_count": 182,
  "num_pages_out": 1,
  "timing": {
    "is_warmup": false,
    "cold_load_s": null,
    "prefill_s": 0.412,
    "decode_s": 5.840,
    "total_wall_s": 6.252
  },
  "depth_checks": {
    "decoder_layers": 12,
    "selected_positions_count": 0,
    "physical_final_block_calls": 183,
    "total_block_evals": 2184,
    "rollback_count": 0,
    "halt_position": null,
    "committed_state_hash_at_selected": "<64-hex SHA-256 over committed step states at matched selected positions, or null if none>"
  },
  "resource_checks": {
    "device": "cuda:0 (GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d)",
    "peak_allocated_bytes": 7516192768,
    "peak_reserved_bytes": 8053063680,
    "allocator_limit_bytes": 10737418240,
    "within_limits": true
  },
  "error_detail": null
}
```

### Enumerated Field Values & Contract Constraints

- `arm` $\in \{\text{"stock"}, \text{"duplicate"}, \text{"repeat"}\}$.
- `phase` $\in \{\text{"warmup"}, \text{"dev\_parity"}, \text{"val"}, \text{"heldout"}\}$. Held-out scoring filters strictly to `phase == "heldout"`; warm-up runs (`phase == "warmup"` or `timing.is_warmup == true`) are preserved in the log but excluded from held-out denominators and warm timing medians.
- `status` $\in \{\text{"ok"}, \text{"runtime\_error"}, \text{"timeout"}, \text{"oom"}, \text{"halted"}, \text{"invalid\_step"}, \text{"unattempted"}\}$.
- `finish_reason` $\in \{\text{"stop"}, \text{"length"}, \text{"halted"}, \text{"error"}, \text{"unattempted"}\}$.
- **Uniqueness:** At most one record per `(page_id, checkpoint, arm)` within a given `phase`; duplicates raise a hard validation failure.
- **Pixel identity:** `image_sha256` must match the committed PNG SHA-256 in [sealed-commitments.json](sealed-commitments.json) and `truth.json`.
- **Whole-output & committed-state parity witnesses:**
  - `raw_text_sha256` must equal `SHA256(raw_text.encode("utf-8"))`.
  - `token_ids_sha256` binds exact generated token IDs (excluding EOS).
  - For every checkpoint evaluated under `duplicate`, `stock` and `duplicate` must both compute `committed_state_hash_at_selected` over the identical predeclared selected-position set $P$ using the exact committed layer-11 KV entry, layer-11 DASH index-key entry `_dash_idx_k[11]`, layer-11 page-RoPE state `_page_rope_state[11]`, and committed token ID at each selected step.
  - `physical_final_block_calls` for `duplicate` must equal `stock.physical_final_block_calls + duplicate.selected_positions_count`.
- **Timing separation:** `timing.cold_load_s` records cold model load separately (only on load record or separate receipt, never mixed into `total_wall_s`). On CUDA, `prefill_s`, `decode_s`, and `total_wall_s` must bracket calls with `torch.cuda.synchronize()`.

## 4. Predeclared Normalization $\nu$, Structural Extraction, and Outcome Taxonomy

### 4.1 Literal Normalization $\nu(s)$
Applied uniformly and blindly to extracted candidate strings before comparison with adjudicated truth $v_\phi$:
1. HTML character entity decode (`html.unescape`, converting `&nbsp;` to space and `&#36;` to `$`).
2. Strip inline HTML formatting tags (`<b>`, `<strong>`, `<i>`, `<em>`, `<u>`, `<span>`, `<p>`, etc.).
3. Unicode NFC normalization.
4. Collapse all whitespace runs to a single ASCII space and strip leading/trailing whitespace.
5. Strip balanced outer markdown emphasis wrappers (`**...**`, `__...__`, `` `...` ``, `*...*`).

**Strictly forbidden:** stripping or padding leading zeros, stripping or inserting `$`, adding/removing trailing decimal zeros, stripping commas, regex-searching for truth-shaped numbers outside a structurally bound pair, or consulting `truth.json` during extraction.

### 4.2 Supported Native Output Structures (Truth-Blind)
[scorer.py](scorer.py) supports native Baidu Unlimited-OCR-2 serializations without false cross-field binds:
1. **HTML tables** (`<table>`, `<thead>`, `<tbody>`, `<tr>`, `<th>`, `<td>`, `colspan`, `rowspan`):
   - Horizontal key-value rows (2-column, paired even multi-column, or 3-column `Label | : | Value`).
   - Vertical header-above-value tables (`<th>`/`<thead>`, alternating label/value rows as observed in Q0 `F07`, and header-row over single data row). Multi-row data tables under a target header abstain (`ambiguous_multi_row_column`).
   - Inline `Label: Value`, pipe-delimited, or 2-line stacked cells inside a single `<td>`.
2. **Markdown pipe tables** (`| ... | ... |`), parsed via the identical 2D grid engine.
3. **Native layout blocks** (`<PAGE>`, `<BLOCK>kind[<LEVELn>][x1,y1,x2,y2]<FORK>` and `<|ref|>/<|det|>`):
   - Inline colon, dotted-leader, wide-space, and 2-line stacked intra-block pairs.
   - Cross-block horizontal right-adjacent and vertical below-adjacent pairs using normalized `0..999` block coordinates, abstaining on ambiguous right-vs-below ties or cross-field shared-value collisions.
4. **Plain/Markdown text lines:** inline colon (`Reference: ...`, `**Reference:** ...`), dotted leaders (`Reference .... ...`), pipe/tab/wide-space separated multi-pair lines, and strictly unambiguous isolated stacked bare-label lines. Prose sentences (`"Reference the voucher"`) and compound labels (`"Total Amount"`, `"Reference No"`) do not match.

### 4.3 Four-State Field Outcome Classification
For each assigned field $\phi \in \{\text{Reference}, \text{Amount}\}$ on each page $p$ (total denominator $N = 12$ across $m = 6$ families):

| Code | Name | Exact condition | Contributes to exact $Y_\phi$ | Contributes to coverage | Contributes to critical wrong |
| --- | --- | --- | --- | --- | --- |
| `Fl` | Failure | Missing page record, `status != "ok"`, `finish_reason != "stop"` (incl. truncation `length` or `halted`), or null/empty `raw_text` | `0` | `0` | `0` |
| `A` | Abstention | Completed output, but target label absent (`0` sightings), duplicated (`>= 2` sightings), empty value, ambiguous structure, or cross-field value collision | `0` | `0` | `0` |
| `C` | Correct posting | Unique unambiguous structurally bound literal value $u$ with $\nu(u) = v_\phi$ | `1` | `1` | `0` |
| `X` | Critical wrong posting | Unique unambiguous structurally bound literal value $u$ with $\nu(u) \ne v_\phi$ (including wrong digits, dropped leading zero, missing `$`, truncated decimal, or misbound wrong string) | `0` | `1` | `1` |

Every assigned field remains in the denominator $N$ in every arm.

## 5. Frozen Scorer CLI Commands

- **Verify sealed commitments against disk (pre- and post-execution):**
  ```powershell
  & "$HOME\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe" -B docs\reviews\WP-0049\scorer.py verify-commitments `
    --commitments docs\reviews\WP-0049\sealed-commitments.json `
    --input-dir "$HOME\eLedgerCare-Speed\WP-0049\sealed\input" `
    --truth "$HOME\eLedgerCare-Speed\WP-0049\sealed\truth.json"
  ```
- **Score frozen held-out predictions JSONL (custodian execution only, after prediction freeze):**
  ```powershell
  & "$HOME\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe" -B docs\reviews\WP-0049\scorer.py score `
    --truth "$HOME\eLedgerCare-Speed\WP-0049\sealed\truth.json" `
    --predictions <frozen_predictions.jsonl> `
    --out "$HOME\eLedgerCare-Speed\WP-0049\review\heldout-scored.json" `
    --phase heldout
  ```
- **Run independent synthetic control suite (CPU only, zero sealed-truth access):**
  ```powershell
  & "$HOME\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe" -B -m unittest discover -s docs\reviews\WP-0049 -p "test_*.py" -v
  ```
