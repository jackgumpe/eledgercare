# Can the reader separate aligned orders and keep a correct repeated top?

The [earlier aligned Maple page](../WP-0118/evidence/output-3.json) retained both orders in one block. It lacked a second box header in which a repeat could suppress the correct top. The new comparison increases the gap before the following order in **both** windows. A distinct header, a repeated token context, and a ban that actually changes a choice are three separate observations.

## Printed comparison

`layout119.material()` returns six PDF pages as bytes and six one-based truth records. Preserve the [WP-0118 text, fonts and positions](../WP-0118/layout.md) except for adding 50 points to both following-order baselines and 100 points to the footer. The page is 792 by 1,224 points. Every line begins at horizontal position 48. Vertical positions below are measured downward from the page top. Heading and footer baselines are 56 and 526.

| Aligned / moved pages | Label | First order and baselines | Following order | Aligned baselines | Moved baselines |
| --- | --- | --- | --- | --- | --- |
| 1 / 4 | Cedar | 701 at 96, 116 | 702 | 226, 246 | 226, 246 |
| 2 / 5 | Maple | 701 at 126, 146 | 703 | 226, 246 | 406, 426 |
| 3 / 6 | Pine | 704 at 96, 116 | 705 | 226, 246 | 226, 246 |

The aligned Maple baseline gap after order 701 grows from 30 to 80 points. Within the matched pair only the two lines of order 703 move, both by 180 points. Staggering 701 between adjacent pages still aims to make their headers differ before the identical payload. A repeat near the next comma also depends on emitted box boundaries, tokenization and horizontal coordinates. No collision is guaranteed.

## Placement endpoint

`reference(lines)` and `assess(row, spans)` retain the [frozen scorer](https://github.com/jackgumpe/eledgercare/blob/7d4e2daebef111cb9d1a3f3a47525370a3287a44/docs/research/WP-0118/layout118.py). For a baseline $(x,y)$, font size $s$ and nominal advance sum $a$ in thousandths of an em, the reference is $[x,y-0.8s,x+sa/1000,y+0.2s]$. Take the envelope for a two-line order. Check separate line boxes individually as well when split. Require unambiguous, complete ordered groups, exact whitespace-folded text, bounded positive boxes and increasing tops. A merged pair can retain all text but fails registration.

Edge errors are observed minus reference, rounded to 0.001 point. The inclusive absolute limits for **left, top, right and bottom are 8, 8, 17 and 8 points**. Each height must reach half its nominal value. The bands tolerate small errors, including a one-step vertical shift of about 1.225 points. The nominal widths do not certify glyph coverage.

Only the `following_band` diagnostic needs new centers. The following order's top is $226-0.8(17)=212.4$ points on the aligned pages and 392.4 on moved Maple. The intervals [204.4, 220.4] and [384.4, 400.4] are disjoint. The [reader](../WP-0015/astra/formats.py#L79) projects grid top $v$ to $\operatorname{round}(1224v/999,3)$ points. Integer tops 167–179 and 314–326 respectively fall within those intervals. For example, copying grid top 173 gives 211.964 points. Its error is −0.436 on aligned Maple and −180.436 on moved Maple. Both can have legal increasing boxes. A band alone cannot establish placement. Check the full `ok` verdict. The other possible band values are `other` and `unmatched`.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0119/layout119_test.py -v` at the repository root. Controls include the real earlier merger, a copied top, combined and split lines, and both sides of every tolerance. Score each three-page request separately through stop, retaining both source occurrences of 701. A missing target conflict in native leaves the intended policy comparison untested for that window.
