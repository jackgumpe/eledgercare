# Did all three pages recover without losing a real repeat?

Run the offline endpoint from the repository root. Each directory supplies `output-w02.json`, `output-w23.json`, `output-w42.json` and `output-w62.json` in WP-0114 format.

```sh
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
python3 -I -B docs/research/WP-0115/recovery115.py docs/research/WP-0114/evidence CANDIDATE_DIR
```

The importable `recovery115.score(archive_dir, candidate_dir)` returns the same JSON-ready dictionary. A completed evaluation exits zero even on a negative result. Read `recovered`. A wrong reference raises an input error (CLI exit 2). Scores include both arms, window digests and errors, every source page and each genuine repeated order. No input is rewritten.

## Keep all twelve source pages

The four archived records at `02f48b65352ddc80e4a24f54c405b73083dc03ce` and the [WP-0113 truth](../WP-0113/truth.json) at `72fb2a3df7353f880e2584dae1a3d3db5ebb3394` are pinned by SHA-256. Use WP-0115 base `d33f689efa346ef87a297afd2ea5994b2678feec` for the readers.

For each window, [WP-0113 raw validation](../WP-0113/raw113.py) checks the native record against the reference rasters, including page slices, generation limits, completion, witness and raw digest. A missing file, failed stop or inconsistent record loses all three pages. For each admitted page, run the unchanged [strict reader](../WP-0086/headings.py) on its own raw slice. A rejection loses that page alone. Give either failure an empty transcript and retain the reason. Loop diagnostics never supply missing text.

Compare the complete whitespace-folded text literally with the printed lines joined by spaces. Keep punctuation, case and every occurrence. In this dense fixture a heading has the form “Delivery note Name”. Each order occupies two period-ended sentences. The closing label follows the last period. Split by this grammar after folding whitespace, irrespective of span breaks. This assesses the 46 printed lines per page even where a single box contains two sentences. Damaged punctuation may merge lines. Separately follow the [WP-0113 numeric convention](../WP-0113/quality113.py) for all digit-only ASCII alphanumeric runs, including stray numbers.

For either lines or IDs, let \(r_{pv}\) and \(c_{pv}\) count value \(v\) on reference and observed page \(p\). Match \(m_{pv}=\min(r_{pv},c_{pv})\) occurrences because each copy can consume only one reference slot on its own page. Sum \(r-m\) and \(c-m\) for missing and extra. Compare sequences separately. Swapping distinct orders can preserve counts and break order. Moving a copy from page 69 to 68 produces both a miss and an extra. For each duplicated code, also consume exact adjacent two-sentence pairs on the correct page, capped by truth. Two copies of 432 on page 67 are legitimate. A third is extra.

## Boxes, loops and decision

The strict reader requires one complete header per payload with positive width and height on the integer 0–999 grid. It projects each coordinate to PDF points by multiplying by the corresponding page dimension, dividing by 999 and rounding to three decimals. Check positive boxes inside the page again. Require strictly increasing tops for this single column. A valid box reusing a preceding row's top blocks recovery even with exact text. Keep the transcript credit. Report vertical overlaps by the one-based index of the earlier neighboring box. Overlap alone does not fail. This tests basic geometry and reading order. It cannot verify pixel alignment, line-level localization or the correct box for every word.

Scan raw field text separately for a repeated sentence above its truth count, including on rejected pages with available boundaries. Scan each captured ID stream for three consecutive identical runs of period 1 through 64 IDs and report the first start (zero-based) and period. Either symptom blocks full recovery. Malformed fields, longer cycles or changing repeats may escape these diagnostics. The literal and multiplicity checks remain independent.

The archive must fail only on pages 67, 124 and 184. The candidate must preserve w02 file bytes exactly and pass all 12 pages, all 552 ordered lines, 264 ordered IDs, geometry, completion and loop checks. The eight repeated codes account for 16 occurrences, including four cross-page pairs. `recovered_pages` and `regressed_pages` report page-level results separately from the control and window loop gates. The chair separately verifies token decoding, custody and the one-call intervention. The synthetic positive test edits fixtures only to demonstrate scorer behavior. It supplies no evidence of actual recovery or generalization.
