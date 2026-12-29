# Can a well-formed order land on the wrong row?

A repeated coordinate may be correct on aligned pages and stale when a row moves. The [guard](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L605-L625) sees IDs. These two matched windows give the evaluator independent evidence of where the following order belongs. No policy sees the references.

## Change two printed baselines

`layout118.material()` uses the [WP-0113 writer and wording](../WP-0113/fixture113.py) and returns one six-page PDF as bytes and six truth records. Coordinates are PDF points from the top left. All pages measure 792 by 1,224. Every line starts at horizontal position 48. Header and footer baselines are 56 and 426. Each order occupies two lines 20 points apart.

| Source pages, aligned / moved | Label | First order and baselines | Following order | Aligned baselines | Moved baselines |
| --- | --- | --- | --- | --- | --- |
| 1 / 4 | Cedar | 701 at 96, 116 | 702 | 176, 196 | 176, 196 |
| 2 / 5 | Maple | 701 at 126, 146 | 703 | 176, 196 | 356, 376 |
| 3 / 6 | Pine | 704 at 96, 116 | 705 | 176, 196 | 176, 196 |

Schedule pages 1–3 and 4–6 as independent prompts. Paired texts are identical. Matching page streams for Cedar and Pine are deliberate. Apply [page scoring](../WP-0115/recovery115.py) to each new reference and count duplicates separately per window. Each expects six orders, including two copies of 701, and 18 printed lines.

The first copies of 701 and their repeats have **different vertical positions in both windows**. Otherwise a long identical header could start a repeat inside the payload. In the [earlier stream](../WP-0115/conflicts.md), starting at the closing bracket gave two IDs through the fork, 27 payload IDs, then five through the next comma. Those 34 IDs could bar a space across pages. If restored, the shifted match can bar the earlier next coordinate. Here even a different left coordinate, field split or spelling can prevent that conflict. The fixture invites it without promising it. Track actual collisions, interventions and abstentions independently of accuracy.

## A placement check after strict parsing

Pass one trusted row and `visible_page(...)["spans"]` to `layout118.assess`. The [reader](../WP-0015/astra/formats.py#L79) already projects each 0–999 grid edge to the corresponding page dimension divided by 999, rounded to 0.001 pt. The assessment keeps these units.

For baseline $(x,y)$, font size $s$ and nominal Helvetica advance sum $a$ in thousandths of an em, use

$$[x,\ y-0.8s,\ x+sa/1000,\ y+0.2s].$$

The advance table in [layout118.py](layout118.py) uses bold for the heading. The writer applies no kerning. This rectangle estimates a line's space on paper. It does not certify ink coverage. Take the enclosing rectangle of two printed lines for a combined order. For separate spans check each line as well as the union.

Require exact text after folding whitespace, bounded positive boxes with strictly increasing tops, and one unambiguous match per group consuming all spans in order. A whole heading, order or footer can occupy one span. A two-line order may instead occupy two adjacent complete lines. Combining orders into one box leaves their individual locations unresolved and fails registration even with exact text. Preserve text scores separately.

Each signed edge error is observed minus reference in points. Allow absolute errors up to 8 left, 8 top, 17 right and 8 bottom, inclusive. Allow about half a body em for position and one em for the terminal advance. Require at least half nominal height to reject thin slivers. These are predeclared engineering tolerances. The per-group `delta_pt` preserves smaller shifts. For example, a 1.225 pt vertical translation of a nominal order passes, roughly one grid step. A precise off-by-one coordinate can escape this test.

Order 703's reference vertical interval is 162.4–199.4 pt on page 2 and 342.4–379.4 on page 5. The acceptable top bands cannot intersect because $180>2\times8$. Copying page 2's box to 5 can preserve text and increasing tops yet miss both vertical edges by 180 points. `following_band` describes the following order's top only. It reports aligned, moved, other or unmatched. Require the full `ok` verdict as well. Failure of any page counts against its window. A strict rejection supplies no trusted boxes.

## Offline controls

From the repository root run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0118/layout118_test.py -v`. The suite projects synthetic boxes through the existing reader and contrasts both wrong placements with valid controls. PDF rendering, actual text generation, native stops and observed guard decisions belong to the separate supervised comparison.
