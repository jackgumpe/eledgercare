# When do line proposals lose print?

**Whole-page row projection kept all 1,116 printed lines exactly once, in order, at the same pixel coordinates as independent reference renders.** This gives a reader the same inputs on all 192 known single-column synthetic pages. Starting from 828 archived Stock boxes with I ([pass 0](../WP-0127/protocol127.py#L10), byte-identical to both Eleven documents) slightly clipped six lines. That is a crop result. The incumbent's own transcription remains unchanged. See the [comparison and proof](../../coordination/WP-0130/plan.md), [detector](lines.md) and [CTC reader](reader.md).

| Projection input | Identical crops / 1,116 | Exact pages / 192 | Clipped | Misses / extras under strict matching |
| --- | ---: | ---: | ---: | ---: |
| Full page | 1,116 | 192 | 0 | 0 / 0 |
| Saved rectangles | 1,110 | 188 | 6 | 6 / 6 |
| One extra point per edge | 1,114 | 190 | 2 | 2 / 2 |

All three returned 1,116 proposals. No mixes, untouched lines, duplicates or order losses occurred. Each failed strict match is one incomplete line and one extra proposal. Full-page detection captures all 444 order starts completely, including all 30 appearances of repeated identifiers. The regional arms retain their associations even on clipped lines. Page and line numbers here start at one, contact indices in the evidence at zero. There is no text deduplication.

For example, page 5 line 20 has 26,123 dark pixels. The saved region ends six columns early, losing 48 pixels. Adding one point still loses 16. The other losses are 16, 9, 40, 16 and 8 pixels on page/line 5/40, 10/1, 124/44, 125/6 and 125/38. Only 124/44 also remains clipped with padding, by eight pixels. A cropped edge need not change the readout. Measure both outcomes with the same weights.

Reference strips provide 67–230 frames. The targets require 17–65 with at least 48 spare on each line. A fixed 64 frames would make page 5 line 42 impossible. Its actual strip has 223. No deficit at 128 establishes representability only. The 87,088-parameter module has passed synthetic gradient and shape checks without training. Use equal-width groups because even masked right padding can affect earlier logits.

**Decision.** Use full-page projection for this specific upright fixture. Retain both regional arms as diagnostics. The clean detector comparison cannot show a transcription gain here because the crops coincide. Test varied margins and layout separately. Touching lines, broken strokes and side-by-side columns defeat the rule on constructed controls. No estimate for scans, new layouts, speed, VRAM, OCR accuracy or release follows.

## Reproduction

The [source freeze](https://github.com/jackgumpe/eledgercare/commit/9fa48322b8edfc23ad65deb136fc6967433132d0) follows a stopped first run at afc4f0a0f7d6ef70836e3099f68ca0c981160ffc. The page number and page arm shared a dictionary key. Renaming the number field allowed recording. No scoring rule or input changed. Both eight-test suites ran again. Use this evidence revision and the [pinned CPU environment](../../coordination/WP-0130/assignment.md) from the checkout root.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
py=/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python
r=docs/research/WP-0130
"$py" -I -B "$r/lines130_test.py"
"$py" -I -B "$r/reader130_test.py"
"$py" -I -B "$r/score130.py"
"$py" -I -B "$r/verify130.py"
```

The final command rerenders and compares the complete [evidence](evidence.json), SHA-256 d24ba2d8a84472d714e11906644236310a31b9132d613663e479fbfc709e2c15. The scorer alone checks counts and controls from recorded contacts. It cannot verify raster provenance.
