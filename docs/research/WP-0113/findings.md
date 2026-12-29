# How did Eleven hold up over 192 pages?

**The end-to-end test failed. Eleven kept a substantial raw speed advantage and reproduced the same failure as Stock.** Stock stopped at page 67. A separately reviewed diagnostic found three malformed pages in both engines and a common mechanism involving genuine repetitions. All order text was legible in the captured fields. The ready-to-use document remains missing.

The earlier [48-page study](../WP-0111/findings.md) measured 325.068 s for Stock and 231.715 s for Eleven on a loaded model. This study uses a [fresh synthetic register](register.pdf) with 64 consecutive three-page inputs. Four dense groups include 22 orders per page. The other pages contain one order each. Each quarter has one dense group, two expanded light windows and thirteen ordinary windows. The [truth](truth.json) lists 444 occurrences of 429 codes in 9,680 words. Fifteen codes occur twice on purpose. The register is four times as long. Each context still has three pages. No longer-context inference, training or optimization change occurred.

## What stopped the document?

On Stock's first pass 22 windows completed, 66 pages and 7,437 emitted tokens. In window 23 the reader rejected a block header on page 67. Its [printed text](interruption.txt) contains `[56,, 475, 616, 507]` before order 433. A second comma where a space and the next integer are expected makes the coordinate list invalid. The strict reader should reject that header. The original run stopped before publishing this window's token IDs. Eleven never entered a timed pass. There is no primary speed ratio. The [failure](evidence/failure.json) remains in the record. No partial document, substitution or corrected box earned credit.

To isolate generation from parsing, the [separate diagnostic](../../coordination/WP-0113/raw-plan.md) retained the three native page slices and every token without correcting them. Admission and exact equality gates stayed in effect. Strict parsing then ran offline on each page with its original dimensions. In the fresh Stock pass all 22 earlier published records matched except for their different parsing representation. Window 23 matched the printed output ignoring terminal newlines. All four diagnostic passes have the same 64 serialized window records and joined document byte for byte, including all 24,565 emitted IDs per pass and all defects. The three nonreference passes contribute 73,695 matched ID positions. This is repeated agreement on one input.

| Measure | Strict page by page | Text inside fields alone |
| --- | ---: | ---: |
| Pages matching the reference after whitespace folding | 189 / 192 | 192 / 192 |
| Orders on their correct pages, counting duplicates | 378 / 444 | 444 / 444 |
| Within-page repeated occurrences | 2 / 8 | 8 / 8 |
| Repeats in different pages of one window | 8 / 8 | 8 / 8 |
| Repeats in different windows | 14 / 14 | 14 / 14 |
| Word edits charged | 1,571 / 9,680 | 0 / 9,680 |

The strict page score leaves pages 67, 124 and 184 empty. All 189 accepted pages match literally after whitespace folding. Three dense pages cost 66 orders and 16.23% of reference words under the whole-page loss rule. Those losses measure unusable pages. They do not mean 1,571 words were misspelled. The field-only observation was added after seeing the failure. It takes text after each native `<FORK>` up to the next markup, ignoring coordinates. Two extra incomplete headers on pages 124 and 184 have no field separator and are explicitly listed in the [trace](../../coordination/WP-0113/mechanism.json). Field text alone cannot certify valid boxes, source alignment or delivery. No repair has been applied.

## Where did the repeated lines matter?

The checkpoint's [generation source](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt) applies a repetition rule before the greedy choice. For one window write $x_j$ for its emitted token at zero-based position $j$, and $x_{a:b}$ for the sequence from $a$ through $b-1$. The window resets at the next three pages. With a 35-token rule, a history limit of 1,024 generated tokens and an empty whitelist, the excluded IDs at decision $j$ are

$$
B_j=\{x_i:34\le i<j,\ i-34\ge\max(0,j-1024),\ x_{i-34:i}=x_{j-34:j}\}.
$$

For $j<35$ the set is empty. A prior 35-token sequence starting at $i-34$ fits exactly when its last token precedes $j$ and its first remains inside the history. If its first 34 IDs equal the current suffix, choosing its last ID would repeat the whole sequence. This gives precisely the set above. The guard writes negative infinity at those logits. Page count limits also operate. The model logged neither the input scores nor an unguarded choice.

The [offline replay](guard113.py) checks an independent suffix index against the pinned native rule at every emitted ID of the first raw Stock pass. All other ID lists are identical. The following four decisions exhaust its nonempty sets at emitted positions. Pages and windows start at one. Local token indices start at zero.

| Page | Window | Repeated order | Earlier → current index | Excluded continuation | Emitted continuation | Strict outcome |
| ---: | ---: | ---: | ---: | --- | --- | --- |
| 4 | 2 | 306 | 195 → 236 | 230 | 271 | valid next coordinate |
| 67 | 23 | 432 | 405 → 447 | space | comma | double comma before 433 |
| 124 | 42 | 553 | 614 → 656 | space | poly | orphan header before 554 |
| 184 | 62 | 677 | 822 → 864 | space | poly | orphan header before 678 |

For example, $x_{371:405}=x_{413:447}$ on window 23. The common decoded suffix ends in `<BLOCK>text[56,`. Token 223, a space at 405, is now forbidden. The next emitted ID is 14, a comma, at 447. The text of the repeated order itself survives. On page 4 the match instead ends after the space. The blocked numeric coordinate belongs to the preceding row and a different, valid coordinate follows. That is a counterexample to treating every exclusion or repeated order as corruption.

The mask makes that specific space ID unavailable at the three failed decisions. This does not prove that the unmasked model preferred it, that every alternative rendering was invalid, or that switching off the guard would improve OCR. The association comes from four crafted cases. The smallest discriminating follow-up would inspect pre-mask rankings at these four fixed prefixes, leaving generation unchanged. A space already outranked before masking would weaken the explanation for that case. A uniquely leading space would establish a different next token under the unmasked scores, conditional on the same prefix and other guards. Whole-document recovery would still need its own test. Neither experiment has been run.

## How much time did Eleven save?

The [original measurement definitions](../../coordination/WP-0113/plan.md) apply to the raw endpoint with the explicit change above. One Linux RTX 5070 Ti, one preloaded worker. Wall intervals include setup, fresh rendering, inference, validation of the captured output, inter-window checks, graph disposal and the joined raw write. They exclude model load, admission, between-pass reset, final retirement and strict text and box conversion. Each pass resets document state. There is no cross-window context or proposed parallel scheduling in these timings.

| Run order | Seconds | Average seconds per page | Peak sampled worker MiB | GPU temperature range |
| --- | ---: | ---: | ---: | ---: |
| Stock 1 | 1,226.836 | 6.390 | 7,482 | 37–67 °C |
| Eleven 1 | 843.359 | 4.392 | 12,184 | 37–45 °C |
| Eleven 2 | 884.919 | 4.609 | 12,186 | 37–50 °C |
| Stock 2 | 1,226.446 | 6.388 | 7,482 | 36–48 °C |

Stock averaged **1,226.641 s** and Eleven **864.139 s**, saving **362.501 s** per register. Dividing the means by 192 gives 6.389 and 4.501 s per page, or 9.39 and 13.33 pages per minute. These are amortized rates. The ratio of means is 1.4195 and the time reduction is 29.55%. In the two mirrored blocks, Stock minus Eleven was 383.477 s and 341.526 s. Both are positive and their mean exceeds the larger within-engine repeat spread of 41.560 s. The diagnostic meets its declared faster criterion. Reversing the order balances a linear position trend. Two pairs cannot establish a population interval or eliminate nonlinear drift.

| Mean window sums in seconds | Stock | Eleven | Time removed |
| --- | ---: | ---: | ---: |
| Pages 1–48 | 306.80 | 212.99 | 30.58% |
| 49–96 | 305.77 | 216.13 | 29.32% |
| 97–144 | 304.52 | 214.93 | 29.42% |
| 145–192 | 304.66 | 214.97 | 29.44% |
| Dense groups, 12 pages | 561.68 | 391.34 | 30.33% |
| Other 180 pages | 660.07 | 467.67 | 29.15% |
| Last six pages | 23.72 | 16.96 | 28.48% |
| 95th percentile three-page interval | 139.71 | 96.08 | 31.23% |
| Longest three-page interval | 141.95 | 99.63 | 29.81% |

Quarter sums omit time outside windows. The dense and tail rows overlap the quarters. Percentile and maximum are the means of ranks 61 and 64 within each pass. The 64 individual windows also met the descriptive faster rule. The four dense groups accounted for 11,562 of 24,565 IDs. The last quarter retained a similar advantage to the first. Unequal content and the raw endpoint prevent attributing differences from the earlier 28.72% to length alone.

Each Eleven pass held 4,844,421,120 bytes of expert banks. Allocated bytes returned to 6,819,699,200 after disposal in both. The highest PyTorch reserve was 11,824 MiB under a 12 GiB cap. The 12,186 MiB process sample includes allocations outside that measure. Temperatures are sampled during the pass. No cause for the 41.560 s difference between the Eleven passes was established. All 22 admission checks passed in each series, including 2,208,588,800 compared BF16 words and 66 invalid-route recoveries per series. Both workers exited and released the device.

The [planning calculation](../WP-0112/README.md) with two hypothetical decode slots and one decision per occupied slot per round gives 17,793 rounds for fixed neighbors and 13,437 with immediate refill, against a counting floor of 12,283. Of the refill rounds 11,128 pair decisions and 2,309 use one slot. This accounts for $2\times11128+2309=24565$ emitted positions. The calculation omits prefill, interference and variable costs. No scheduling gain in seconds was measured.

## Reproduce without a GPU

Run from the repository root at this report's revision with Python 3.12. The [full totals](../../coordination/WP-0113/summary.json) and [field and mask evidence](../../coordination/WP-0113/mechanism.json) retain the precision used for every comparison. The offline scripts require only the repository and Python standard library. Rebuilding the compact token fragment map separately requires the exact local tokenizer. Each window's concatenated fragments must reproduce the raw string.

```bash
set -eo pipefail
rd=docs/research/WP-0113
co=docs/coordination/WP-0113
python3 -I -B "$rd/raw_precheck.py"
python3 -I -B "$rd/recount113.py" | cmp - "$co/summary.json"
python3 -I -B "$rd/guard113.py" | cmp - "$co/mechanism.json"
python3 -I -B "$co/crosscheck.py" | cmp - "$co/crosscheck.txt"
python3 -I -B "$co/negative.py" | cmp - "$co/negative.txt"
```

Original evidence aa433932b1900f6715e518dcb1f86e9556e1d17b. Separate diagnostic evidence 3495b5570ac222ff018197e2f721fafad8f6b993. Reader 94c0aa186416d23185cd26685ddbb255a5cb1434. Derived records b30c59a8c3fbe762b4e49112f642a0c9ef596ec3. WP-0113 is a synthetic, single-register experiment. Conclusions are restricted to these inputs and builds. No architecture or product change follows automatically.
