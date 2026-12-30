# Why a reader that gets 382 of 384 new strings right still misses order numbers

**Keep Eleven with immediate spacing I as the baseline.** The 87,088-parameter convolutional CTC reader learned clean synthetic text. It read only **7 of 444 order identifiers** on our known register, including 2 of 30 repeated appearances. It did this even with the reference crops. The detector had preserved every printed line.

## Success on unseen strings depends on tight geometry

After 2,800 CPU updates on 12,288 distinct synthetic strings (42,405 presentations), the last checkpoint passed the [prespecified clean screen](../../coordination/WP-0131/plan.md) of at least 346 exact lines and at most 2% character edits. This result covers new combinations from the same generator, fonts and layout. It does not estimate general OCR accuracy. Every evaluation character appeared during training.

| Input | Exact / 384 | Repeated digits / 128 | Mixed IDs / 128 | Word pairs / 128 | Edits / 3,046 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initialization, tight | 0 | 0 | 0 | 0 | 5,610 (184.18%) |
| Trained, tight | 382 | 128 | 128 | 126 | 2 (0.066%) |
| Trained, four white pixels per edge | 256 | 127 | 71 | 58 | 221 (7.26%) |
| Trained, one-degree rotation then tightened | 242 | 113 | 72 | 57 | 258 (8.47%) |

Edits include insertions, so the rate may exceed 100%. No output was empty. One clean error was an extra w in “Miw hjjsc”. The two perturbations were separate, absent in training and include the effects of resampling. The clean result gives little assurance about a different crop.

## Why the register fails

The 192-page development register yielded 643/1,116 exact lines, 1,054 edits in 49,306 characters (2.14%) and **zero exact pages**. Of the 384 lines no wider than the training maximum of 97 frames, 378 were exact with 6 edits in 7,648 characters. Beyond that width, 265/732 were exact with 1,048 edits in 41,658 characters. Order sentences and headings differ in content, layout and length. These groups cannot establish that the extra width caused the failures.

The four crop paths have the same totals. Reference and whole-page detection supply identical input. Starting from archived boxes clipped six lines. One prediction changed on page 125 line 38 from “Order 7” to “Order 78” where the intended prefix was “Order 579”. Both have two edits. The padded arm changed no predictions. These few cuts cannot establish general clipping tolerance.

The primary prefix rule requires “Order ” and the correct three digits followed by a space on the expected line. There were zero false order prefixes on other lines. The reader returned the correct digit sequence just seven times even if we ignore prefix spelling. On 169 order lines it emitted no digit. On 443 it retained the leading “Order ” and ended with the exact suffix following the reference code. The two checks can overlap. Page 5 line 42 had 223 frames for a target needing 65 and still lost 344. This is a recognition failure despite representable alignment.

The incumbent passed all 192 pages, 444 order appearances and the word-edit test in [WP-0127](../WP-0127/findings.md). Those scoring rules differ from this literal line test. Neither speedup nor an exact character comparison to Baidu has been measured.

## The failure depends on how the digits are cropped

The [offline order viewer](orders.html) shows the actual normalized inputs beside the reader outputs for all 444 appearances. Open the local file in a browser.

After the primary result, we [froze a diagnostic](../../coordination/WP-0131/diagnosis.md) using the same checkpoint on every order line. The cuts use **known template positions**. They do not locate arbitrary order numbers. Each candidate must return the whole target with no extra symbols. Empty predictions incur every missing character.

| Crop | Exact / 444 | Repeated / 30 | Empty | Edits / characters |
| --- | ---: | ---: | ---: | ---: |
| “Order 344” style prefix, full line height | 6 | 2 | 0 | 1,028 / 3,996 |
| Same prefix, tightened vertically | 444 | 30 | 0 | 0 / 3,996 |
| Digits alone, full line height | 6 | 2 | 62 | 1,036 / 1,332 |
| Digits centered, unchanged canvas size | 44 | 1 | 21 | 725 / 1,332 |
| Digits alone, tightened vertically | 444 | 30 | 0 | 0 / 1,332 |

Simply cutting away the other words left 438 wrong. Vertical tightening recovered all 438 in each paired comparison with no losses. Centering rescued 44 and lost six. The original ink was 49–51 pixels tall within 67–68 rows. After normalizing to height 32 it occupied nominally 23.1–24.4 rows. Tight cropping gave it 32. For example, the isolated 344 on page 5 read as “x”, then “3” centered, then “344” tight. The tight prefix also read “Order 344”.

This change works even without sentence context. It implicates crop geometry and resampling. Height, offset, horizontal scale and alignment to the stride change together. We cannot attribute the gain to any one. The training generator puts digits alone or alongside capitals. It never embeds them in sentences with descending letters such as p or y. Missing training variety is another plausible explanation. The diagnostic does **not** change the primary 7/444 or qualify an automatic detector. [Per-order outputs](diagnosis.json) retain all failures.

The [systems reviewer](../../agent-reports/eld-owner-probe/WP-0131/001_2026-12-30_review_eld-owner-probe.md) pointed out that the diagnostic checks the white runs at two template cuts. In a separate [chair check](../../coordination/WP-0131/gaps.py) after review, both cuts were in distinct white runs for all 444 fields. The left runs were 22–23 columns wide and the right runs 26–38. **51 fields also had a gap at least 15 columns wide inside the number.** For example, 311 on page 4 line 20 has 21 blank columns inside it. Splitting on every such gap would break these identifiers. This extra check was outside the independent review and does not change any saved result.

**Next experiment.** Compare automatic word or field proposals plus local normalization against whole-line training with numerals embedded at varied offsets and relative heights. Use the same unseen layouts and give no credit for missing or spurious fields. Include an untouched line-reader control and the incumbent. Test whether gains survive when the cut positions are unknown before investing in another decoder. This is a proposal only.

## How to reproduce the measurements

[Design, exact decision thresholds, populations and proofs](../../coordination/WP-0131/plan.md) · [Detailed counts and raw predictions](predictions.json) · [Fit log](fit.json) · [Input geometry](../WP-0130/findings.md).

Executed from [this revision](https://github.com/jackgumpe/eledgercare/commit/e92a7014649c846110a4ee3ca3dc238c2f2249e3), after preflight at [the source freeze](https://github.com/jackgumpe/eledgercare/commit/421d5af46a47f4170403627f455335024d84af15) and another preflight with the same source on the execution revision. The initial and final controls are evaluated in separate model states, created from the same seed and checked against the same labels. Greedy readout only. The preflight hash covers the exact-width training tensors. Scripts assume the assigned local CPU environment. At this evidence revision run

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=3
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
py=/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python
x=docs/research/WP-0131
python3 -I -B "$x/score131.py"
python3 -I -B "$x/diagnose131.py" check
"$py" -I -B "$x/fit131.py" check
"$py" -I -B "$x/read131.py" replay
"$py" -I -B "$x/diagnose131.py" replay
```

The first two commands reconstruct counts from published predictions without numerical libraries. The third regenerates training data and tests a gradient in evaluation mode with no update. It does not test batch normalization in training mode. The final two replay from the private 365,798-byte reader.npz in /home/eledgercare/eLedgerCare-Speed/WP-0131/chair/fit, SHA-256 faefe05fe8000f0c01a08467fa9e1ed9e23eb513d247399309dc401a3c2933f4. They need that local file. According to the chair’s terminal timing, the optimizer ran once for 38.180 seconds including setup in its timed section, 50.711 seconds for the fit process with data preparation. These are CPU development times. They do not measure end-to-end page throughput or VRAM. No production change or further training follows.
