# WP-0051 first check (eld-rd-reviewer, working return, not canonical /001)

Author: eld-rd-reviewer, Claude Code, model claude-opus-5-5 (Opus 5.5) as exposed to this session.
Worktree: eledgercare-worktrees/w051-review, branch review/wp-0051-stock-archive, HEAD f3442beb (clean at start).
Scope: offline reads of public synthetic WP-0015 dev only. I did no OCR, rendering through a model, GPU work, unsealing, or repair. I read no other reports.

## Method

1. I hashed the source PDFs in `docs/evaluation/WP-0015/dev/{dense,short,boundary}/source.pdf` with SHA-256. They match the `plan.json` and `raw-001.json` `source_sha256` values for native-initial-02 (dense a2fd2c3d…9d64, short 10f84af9…402a, boundary b276156f…4966).
2. The pinned pypdfium2 is not installed in my plain Python, so I did not reproduce the pipeline's 300-dpi raster (rgb 01ea630b…). Instead, I decoded the PDF's single embedded `/Scan` image XObject directly with zlib. It is 1224x1584 grayscale, and the decoded SHA-256 is 53da952d8c596afea826288e20543526f81a077a8c5392953527859a6b663d2f. I then cropped it and inspected it by eye. These are actual source pixels, but not the model's raster.
3. Model and arm, as recorded only: `load-native.json` gives model_revision 0480966938291445591f69f08a13b041c073a96a, bf16, RTX 5070 Ti, and renderer pypdfium2 5.15.2 at 300 dpi. In `plan.json`, every request has mode `native`. I did not independently verify checkpoint bytes.
4. I joined `truth.json` cells (row, col) to the raw `<table>` in `03-dense-native/raw-001.json` `raw_output`, to `page-001.json` `tables[0].rows`, and to `spans`.

## Decisive values, WP-0015 native-initial-02 / 03 dense (page 1)

Printed values are confirmed from source pixels.

| Row/col | Printed (pixels = truth) | Raw model output | page-001 table |
|---|---|---|---|
| hdr text | `Order WO-O1I8` | `Order WO-O118` | span `Order WO-O118` |
| r1 Stock ID | `I0-701` | `I0-701` | `I0-701` |
| r2 Stock ID | `10-7O1` | `I0-701` | `I0-701` |
| r5 Stock ID | `PX-110` | `PX-110` | `PX-110` |
| r6 Stock ID | `PX-I10` | `PX-110` | `PX-110` |
| r1 Batch | `O18` | `O18` | `O18` |
| r2 Batch | `018` | `018` | `018` |
| r5 Batch | `L11` | `L11` | `L11` |
| r6 Batch | `L1I` | `L11` | `L11` |
| r2/r6 Service item | `Seal, high pressure` / `Return coupling` | same | same |
| r3/r4 Batch | empty | `<td></td>` | `''` |

## Findings

- **F1. Substitution, not missing extraction.** Every failing stock/batch value is present in the correct row and column. Headings are correct, row count is 7 = 7, and each row's Service item is correct. Values are not omitted or shifted to the wrong row or column. The wrong value is a well-formed string, and the downstream page table carries it unchanged. Raw and page values are byte-identical for every table cell.
- **F2. Each wrong value equals a real value in the adjacent row.** Raw r2 `I0-701` equals r1 exactly. Raw r6 `PX-110` and `L11` equal r5 exactly. I cannot tell from these strings alone whether the model copied the neighbor or misread confusable glyphs (1/I, 0/O) on its own. Both explanations give the identical output, because the fixture builds each perturbed row as a confusable variant of its neighbor.
- **F3. Evidence that bears on the mechanism:**
  - (a) The same confusable collapse happens where no neighbor exists: `WO-O1I8` became `WO-O118` in the header text, and short `CL-I0O7` became raw `CL-1007` in `02-short-native/raw-001.json`. So a plain glyph-normalization mechanism exists without any neighbor.
  - (b) The Batch column is a matched control. The model kept `O18` (r1) and `018` (r2) distinct, so in this same row pair it did not copy the neighbor and did not collapse O/0.
  - (c) The r2 Stock ID changed three positions at once (1→I, 7O1→701), and each change moved toward r1's string.

  Conclusion so far: substitution is established. Neighbor-copy versus glyph-normalization is **not decided** by these data. The two explanations are confounded by the fixture's design. The deciding observation would be a confusable ID whose neighbor differs, or a non-confusable perturbed duplicate. I do not have one in the inspected dev pages.
- **F4. Exact whitespace.** The printed line `Bay 04     Technician R. Vale     Shift B` (5-space gaps in truth.json) becomes single-spaced in raw and page output. The empty Batch cells r3/r4 leave a double space in the page span text (`4.86  BF-081`). This is not field-bearing for the stock IDs.

## Not done or limitations

- I have not yet inspected the short or boundary pages beyond short raw-001. I have not checked boundary pages 1-4 or windows.
- I have not inspected WP-0007 F01/F07 mapper omissions, so I make no claim about durable downstream product extraction beyond `page-001.json`.
- I did not reproduce the model raster. I did not verify checkpoint bytes or the model's actual initialization.
- Scratch scripts and crops are outside the repo in %TEMP%/w051chk. Nothing was staged, committed or pushed.
