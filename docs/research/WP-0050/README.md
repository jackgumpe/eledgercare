# WP-0050 · Located reading, termination and field ownership (author candidate)

Author: eld-owner-probe (Claude Opus 5.5, high requested). Base `597c007f9d54a3dbd41a45d6426b8838542a39fa`. Status: CPU candidate only. No native, GPU or fresh-cohort execution has happened. The source, metrics and controls below are construction plus constructed toy checks. They are not results.

## 1. Question and what is measured

When the decoder runs its final block twice at the field-v1-selected positions (the duplicate arm) or feeds the first block output back into it (the repeat arm), what changes on a fresh page? We separate these possibilities:

- **Termination:** a clean native stop, the 1,536-token cap, a halt, an error, or a missing row.
- **Visible content returned:** whether each marked printed item is covered by an emitted box (geometry) and whether its literal is read exactly at that location.
- **Located reading of each target value:** the emitted glyph string at the marked source region. A string printed elsewhere on the page earns no credit.
- **End-to-end extraction by the frozen selector,** together with the provenance of the evidence region it chose.

Arms per checkpoint (θ0 stock and fitted step 8):

- **stock:** no hooks. It is the ordinary timing baseline at θ0. At the fitted checkpoint the head is replaced by the sidecar.
- **observe:** a one-pass state and parity control. It is excluded from efficacy.
- **duplicate** and **repeat:** the two depth arms.

Required contrasts (`located.CONTRASTS`):

- θ0 stock → fitted stock;
- stock → duplicate at each checkpoint;
- duplicate → repeat at each checkpoint;
- θ0 stock → fitted repeat.

The primary set has 6 units × 8 arms = 48 page-arms. Each arm has a field denominator of 12 (6 × {Reference, Amount}) and a page denominator of 6. Missing rows, caps, errors, abstentions and ambiguities stay in the denominators.

## 2. Geometry (pinned before any fresh output)

Symbols:

- *W*, *H*: source width and height in pixels.
- Truth box *b* = [x0, y0, x1, y1): half-open source pixels, origin at the top left.
- Native box *n* ∈ {0..999}⁴.

The primary transform is the native `draw_bounding_boxes` rule of the pinned `modeling_unlimitedocr.py`: m(n) = [n0·W/999, n1·H/999, n2·W/999, n3·H/999].

There is also a sensitivity transform, `letterbox`. It maps n through the 1024² `ImageOps.pad` canvas that the encoder sees. It is reported separately and never mixed with the primary transform. On a square page the two transforms coincide.

Coverage is o(i, e) = |b_i ∩ m(e)| / |b_i|. An element e covers item i iff o ≥ τ = 0.5. The worked example below (`controls.geometry`) shows that n = [0, 0, 999, 999] on 1700×2200 maps to [0, 0, 1700, 2200]. The letterbox transform maps the same box to x ∈ [−249.3, 1951.45]. On a portrait page, then, the two conventions disagree horizontally. That is why the convention is predeclared rather than chosen afterwards.

The parsed syntax is `<PAGE>`, then `<BLOCK>type[<LEVELn>][<BBOX>][x0, y0, x1, y1]<FORK>body`. Tables in the body are split into cells. The parser also handles the `<|ref|>…<|det|>[…]` grounding form and plain text without boxes. A box is *invalid*, and therefore unlocated, when it does not have exactly 4 integers, has any value outside 0..999, or has x0 ≥ x1 or y0 ≥ y1.

## 3. Located reading of a target item t (`located.read_target`)

Let A be the set of boxed elements that cover t. For each e ∈ A, let M(e) be the set of truth items that e covers.

- **M(e) = {t}:** an *isolated* reading. The reading is the element's text.
- **Otherwise:** an *anchored* reading. The truth label's own text acts as a structural anchor inside e. The forms are inline `LABEL[:] value`, which ends at two or more spaces, a tab or ` | ` (as the frozen B1 rule), or a label-only unit followed by the next unit.
  - Two or more anchors give `ambiguous` (`anchor_tie`).
  - No anchor gives `exact_merged` if t's literal occurs exactly once with token boundaries. This is coarse, so it counts as diagnostic only. Otherwise the result is `unobservable_merged`.

Classes:

- **Located-correct:** `exact`.
- **Wrong at the location:** `wrong`, split into `glyph` (Levenshtein ≤ max(1, ⌊0.34·|t|⌋)), `other_item` (equals another truth item's text) and `whole`.
- **Unobservable or absent:** `ambiguous`, `empty`, `exact_merged`, `unobservable_merged`, `partial` (0 < max o < τ), `missing`, `missing_unboxed`, `nonspatial`, and `truncated_prefix` (diagnostic only).

Several aligned elements with identical readings keep their class and are flagged `repeated_location`, which makes them non-unique. Several aligned elements with different readings give `ambiguous`. Ties are never broken by score. Truth is used only to score, never to choose a box.

A row with a stop is analysed authoritatively. A capped, halted or error row is **F** for every field. A capped row's visible prefix is analysed only under `diagnostic_prefix`.

## 4. End-to-end selection and provenance

The selector is WP-0049 `scorer.bind` (author v2), imported unchanged. It produces codes C, X, A (with the abstention reason) and F.

The evidence block is recovered blind with the frozen parser:

- B2 uses the frozen `_right_or_below` (or the next block when there is no box).
- B1, B3, B4 and B5 use the single block that holds the unique label sighting.

The region class compares that block's box with the truth items: `own_value`, `wrong_owner`, `distractor`, `merged_multi`, `label_only`, `content_only`, `unlocated`, `nonspatial`, or `provenance_k` when k ≠ 1 candidate blocks are found.

*strict* = C ∧ `own_value`. A correct literal taken from a distractor location counts as C and not strict.

## 5. Paired events (co-occurring tags per field; `located.pair_events`)

- **Termination:** `recovered_termination` and `lost_termination`.
- **Readings, with both arms stopped:**
  - `corrected_misread`: an observed wrong literal becomes exact at the same location. `_unique` is added when neither arm has repeated locations.
  - `newly_present`: an absent or unobservable reading becomes exact.
  - `new_misread`, `lost_reading`, `changed_misread` and `pairing_ambiguity_change`.
- **Capped → stopped:** `added_after_truncation` or `exact_after_truncation_prefix_had_exact`. These are never counted as corrections.
- **Selection:** `e2e_recovered`, `e2e_damaged`, `new_wrong_binding`, `new_wrong_owner_or_distractor`, `changed_region`, `new_abstention` and `changed_abstention`.

Per-family (per-page) deltas, the equal-family mean, up/down family counts and complete transition tables are reported for termination, located class and end-to-end code.

## 6. Recheck rule (immutable; `located.select_recheck`)

The rule is applied after the primary is frozen. Pages are taken in frozen `pages.json` order, and checkpoints in θ0 then fitted order. The first page that meets the highest available priority is chosen:

1. `corrected_misread_unique` from duplicate → repeat, with both arms stopped.
2. A newly `wrong_owner` posted bind from duplicate → repeat.
3. A cap → stop from duplicate → repeat.
4. Otherwise, the first family.

The output is only `{page_id, priority, reason}`. The recheck reruns all 8 arms on that page with label `RC` and never enters the primary set. `compare-recheck` compares the full token sequences, texts, statuses, committed-state digests and (with truth) the located/e2e/region codes.

## 7. Preregistered development controls (`controls.py`; invented strings; all pass at this candidate)

| Control | Required outcome |
| --- | --- |
| perfect | exact, C, own_value for both fields; 6/6 items covered |
| inline label+value block | anchored exact, strict C |
| same value elsewhere | located `missing`; e2e C from `distractor`; not strict |
| both readings exist, wrong owner (labels swapped) | located exact; e2e X, `wrong_owner` |
| missing boxes (plain text) | located `nonspatial`; e2e C, region `nonspatial`, not strict |
| repeated / spatial tie | different readings → `ambiguous`; identical → exact but not unique |
| multiple items merged | anchored → `anchored_merged` exact, region `merged_multi`; unanchored → `exact_merged` |
| cap with visible prefix | F authoritative; prefix: Reference exact, Amount `truncated_prefix` |
| normal stop with omitted content | Amount `missing`, A (`label_without_value`); 3/6 covered |
| correction vs newly present | wrong→exact = `corrected_misread_unique`; absent→exact = `newly_present` only |
| capped → stopped | `added_after_truncation` vs `…prefix_had_exact`; never a correction |
| wrong kinds | glyph / whole / other_item |
| geometry | native-draw and letterbox worked example; invalid and BBOX-wrapped boxes |

## 8. Native entry and plan (`runner.py`)

One unit is one process. It has one cold load, one excluded θ0 stock warm-up on the exposed development page T2-p0 (WP-0049 fixtures-v2), and 8 scheduled measured arms. That is 9 passes per unit. The qualification page is the exposed development page T1-p0.

The schedule is `w50.rotation(i)`, where i is the unit's index in the frozen `pages.json` order:

- Checkpoint blocks alternate, with θ0 first at even i.
- Within the first block the arms follow Williams row i mod 4. Within the second block they follow row (i+2) mod 4.
- Model returns are never used.

Each call writes a journal `start` before the call and an `end` or `abort` after it, each with an fsync. The `wp49-raw/2` row is written by the unchanged `Worker.call`.

On a resume, `plan --resume-of DIR` builds a new plan with a new directory. The new plan covers only the scheduled positions that have no raw row; failed rows are outcomes and are never rerun. The plan records the prior plan, raw and journal digests and the interrupted positions. Analysis refuses any (page, checkpoint, arm) that appears twice.

The packet ledger charges every unit without a finished receipt its full planned passes, against 84.

The device limits applied to the imported worker are: a 10 GiB allocator (the WP-0049 qualified value, below the 12 GiB maximum), 11 GiB free at load, and 2 GiB free during the run. Lease, census and sole-owner enforcement belong to the coordinator's outer supervisor.

Private plan schema `wp50-plan/1`:

```text
schema, packet, phase (qualification|primary|recheck), label (Q|P|RC)
source {commit, wp50_tree, wp49_tree (03fbf11e…), base}
unit {page_id, source (dev-fixture|sealed-input), input_dir, image, image_sha256, index, pages_json_sha256?, png?}
warmup {page_id T2-p0, input_dir, image, image_sha256, checkpoint theta0, arm stock}
checkpoints {theta0 {sha256 null}, fitted {path …/sidecar-0008.safetensors, sha256 e66457db…}}
operating {prompt, selector field-v1, max_new_tokens 1536, ngram_window 128, q0_kwargs, max_selected 96, expected_cap}
schedule [{position, checkpoint, arm}]          (rotation(index), or the missing suffix on resume)
phase_limits {passes = 1 + len(schedule), wall_s = 900 + 150·passes}
outdir (unique, never overwritten), resume null|{prior_outdir, prior_*_sha256, completed_positions, interrupted_positions}
recheck null|{prior_freeze {path, sha256}, choice {path, sha256}}, expect {theta0_stock_token_ids_sha256?}
```

Run directory: `plan.json`, `launch.json`, `stdout.log`, `stderr.log`, the child environment directories, and `unit/{plan.json, raw.jsonl, native.stream.log, journal.jsonl, worker-identity? , unit.json}`. `unit.json` holds:

- identity, preflight (model and runtime hashes before load) and preflight seconds;
- the load receipt, including `cold_load_s`;
- free device memory before and after;
- the post-measurement weight hash and the postflight stat check;
- passes, statuses and positions;
- the qualification gates (WP-0049 D0–D7 per checkpoint plus the stock stop), or the same facts labelled as blind parity on fresh pages.

Commands (repository root of the detached execution checkout; `PY` = `C:/Users/jackg/eLedgerCare-Q0/WP-0005/venv/Scripts/python.exe`):

```text
CPU (CUDA_VISIBLE_DEVICES=-1):
  PY -B -m unittest discover -s docs/research/WP-0050/tests -v
  PY -B docs/research/WP-0050/located.py selftest
  PY -B docs/research/WP-0050/runner.py plan --phase qualification --out <private>/plan-qual.json
  PY -B docs/research/WP-0050/runner.py plan --phase primary --page <opaque id> --out <private>/plan-uK.json
  PY -B docs/research/WP-0050/runner.py verify --plan <plan>
Device (coordinator, inside its outer supervisor and sole lease):
  PY -B docs/research/WP-0050/runner.py launch --plan <plan>
CPU after a unit:   runner.py gates --unit <run>/unit [<resume>/unit …]
Custodian (after primary freeze):
  located.py check-truth --truth T --images <sealed/input> --out R
  located.py analyze --rows <runs…> --truth T --pages-json <sealed/input>/pages.json --out-private P [--out-public Q] [--recheck-choice C] [--convention letterbox]
  located.py compare-recheck --primary <runs…> --recheck <rc run> --truth T --out R
```

## 9. Limits and what is not available

- Nothing in this candidate has run on a device. Qualification, timing, cold load and every efficacy quantity are unmeasured.
- The six fresh pages are synthetic designs held by the custodian, so any result will describe those designs only. There are no camera or customer measurements, and this packet can never produce them. This permanent absence is a separate thing from native results on these six synthetic designs, which do not exist yet.
- The located reading resolves the location only at native block granularity. Glyph-level localisation inside a block depends on the label anchor, and an unanchored multi-item block can only yield `exact_merged` or `unobservable_merged`.
- The τ = 0.5 cover threshold, the 0.34 glyph-edit fraction and the raster thresholds (ink luminance < 160 and rules ≤ 2 px) are predeclared, not fitted. The `letterbox` sensitivity analysis exists because the true box convention of the native model was not independently established here.
- Only the author v2 selector is implemented. The earlier governing binder is not part of this module.
