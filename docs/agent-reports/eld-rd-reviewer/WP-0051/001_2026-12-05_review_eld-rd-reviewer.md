# WP-0051 independent review of the saved ordinary-stock field audit

- Author: eld-rd-reviewer. Claude Code session `b6abc1d8-b3b7-4f1b-820d-e8727970ea8f`. Requested Opus 5.5/high; the session reports model `claude-opus-5-5`. I am not an author of the candidate.
- Repository/branch/worktree: jackgumpe/eledgercare, `review/wp-0051-stock-archive`, `eledgercare-worktrees/w051-review`.
- Reviewed candidate: `9ea5e15f3d7d590967f2501475ccc642340f79d1`. Files: [field-audit.md](../../../coordination/WP-0051/field-audit.md) and [replay.py](../../../coordination/WP-0051/replay.py). Base `f3442beb` / `5c37a791`.
- Earlier independent working return (before I saw the candidate): [first-check.md](../../../reviews/WP-0051/first-check.md).
- Category: review. Next: eld-coordinator disposition.

## Verdict

**Accept the candidate's nine-triad findings as accurate on the archive. There are two scope notes and some checks that remain open (below).** For every one of the nine fields, I checked the source, the raw row, the saved value and the score independently. I found no factual discrepancy in the nine printed, raw or final values. Its main causal claim, that the F07 header token `Net Liner` caused the omission, survives a one-token counterfactual on the frozen mapper.

## Methods actually run (offline; no OCR, no model or GPU import, no unsealing, no repair)

1. `python -I -B -S docs/coordination/WP-0051/replay.py` at the candidate, run from the repository root. Output:
   `WP-0015: 3 distinct saved launches; 2 PDFs; 4 selected fields verified.` /
   `WP-0007: 2 measured documents; 5 selected fields verified, including 2 absent mapped values.` Exit 0.
2. WP-0015 pixels: I decoded the embedded `/Scan` image of `docs/evaluation/WP-0015/dev/dense/source.pdf` (1224x1584 grey) directly with zlib and cropped it by eye. The PDF SHA-256 values match `raw-001.json` for dense, short and boundary.
3. WP-0007 pixels and text layer: I imported only `pypdfium2` from the existing Q0 venv `site-packages` through a `sys.path` append under `python -I -B -S`. With it I extracted the text layer and rendered crops at 300 dpi of F01 p1 and F07 p2 around the PDFium character boxes.
4. Independent joins: my own scripts (kept outside the repo) parse the raw `<tr>` rows, run the frozen `qualification/baseline/native.py` `extract_prediction` with `mapping.json`, and read `scores.json` `cells.details`. They do not use the candidate's assertions.
5. Diagnostic counterfactual, not a repair: in memory, I replaced the single p2 header cell `<td>Net Liner</td>` with `<td>Net Line</td>` and re-ran the frozen mapper.
6. Historical dispatch: I ran `git show 82206bc4…:docs/research/WP-0015/astra/{trial,native}.py`.

## Exact observations

| Field | Printed (source) | Raw (exact) | Saved/final | Agrees with candidate |
|---|---|---|---|---|
| Short ticket | `Ticket CL-I0O7` | `<FORK>Ticket CL-1007` | span `Ticket CL-1007` | yes |
| Short gauge | `Gauge reading 0.81 bar.` | identical | identical | yes |
| Dense r2 Stock ID | `10-7O1` (pixels) | `<tr><td>I0-701</td><td>Seal, high pressure</td>` | `I0-701` | yes |
| Dense r1 Stock ID | `I0-701` (pixels) | `<tr><td>I0-701</td><td>Seal, low pressure</td>` | `I0-701` | yes |
| F01 P01 part_sku | `CAP-45-5MFD-440V` (text layer x1 and pixels) | `<td>CAP-45-SMFD-440V</td>` | score predicted `CAP-45-SMFD-440V` | yes |
| F01 P02 part_sku | `CONT-24V-2P30A` (text and pixels) | identical | identical | yes |
| F07 p1 L01 sku | `WO-004701` | `<tr><td>L01</td><td>WO-004701</td>` | `WO-004701` | yes |
| F07 p2 L09 sku | `WO-004724` (text and pixels) | `<tr><td>L09</td><td>WO-004724</td>` | score `None`; mapper `unmapped_table_row` at location [2,3] | yes |
| F07 p2 L10 net | `$100.00` (text and pixels) | row ends `<td>N</td><td>$100.00</td></tr>` | score `None`; `unmapped_table_row` at location [2,4] | yes |

- Raw SHA-256 values: F01 `4f8fc551…5c24`, F07 `893bf578…517e`. They match the candidate and the score's `raw_sha256`.
- F07 p2 is printed `Net Line`, with no "r" in the crop. Raw p2 header ends `<td>Tax</td><td>Net Liner</td></tr>`. The raw p1 header is exact.
- Counterfactual: changing only that one token makes a p2 `line_items` table appear with 8 rows, and L09 `WO-004724 … $54.80` and L10 `LAB-004724 … $100.00` map correctly. This confirms that omission happened downstream and was triggered by the header, not by OCR loss of the values. No neighbor value was bound: the saved result is JSON null, not a wrong value.
- Dense control (from my first check, not in the candidate): Batch `O18` (r1) and `018` (r2) were emitted distinctly in the same row pair. Copying from the neighbor and confusing similar-looking characters remain confounded for the Stock ID, as the candidate states.
- Historical path: at `82206bc4`, `trial.py` constructs `Native(run)` for mode `native`. `native.py` verifies the model sources, loads them via `rt.load_model`, checks that `lm_head` is bf16 and calls `runtime.run_infer_multi`. `load-native.json` binds revision `0480966938291445591f69f08a13b041c073a96a` with 8 verified modules. The replay additionally asserts `crop_mode` false, `finish_reason` stop, and identical raw text, token IDs and page across native-initial-02, dev-ab-01 and dev-ba-01.

## Scope notes and discrepancies (none change the nine values)

- **S1. The omission is broader than two fields.** The `Net Liner` header causes the whole F07 p2 line-item table to go unmapped: all 8 data rows, every column. L09 and L10 are a sample of that loss. The p3 header also differs from the p1 header (`Disc%*` versus `Disc%`). I did not determine whether p3 carries line rows that were likewise lost.
- **S2. The candidate calls its sample "purposeful".** I agree: it supports no rate, and the three WP-0015 launches are repeats of the same input, not independent samples.

## Not verified or open

- I did not rerun the AB/BA identity independently. I relied on the replay assertions, which I read and which passed. I also did not check the order of requests in each session.
- I did not compare the 300-dpi RGB SHA-256 of my F01/F07 renders against `*.render.json`. The candidate's claim that its renders match is unchecked by me. My WP-0015 crops are from the embedded image, not the model raster.
- I did not inspect checkpoint bytes, `preflight.json` (18 files), or the AST of `backend_torch.py`/`runtime.py` at `e22c6730`.
- I did not read the frozen mapper's header-match code directly. The "exact whole header" mechanism is supported only by the counterfactual result.
- I did not inspect the WP-0015 boundary family.
