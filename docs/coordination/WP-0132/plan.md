# Can we form the correct crop without template cuts?

The signal to explain is the gap between seven correct whole-line IDs and 444 correct tightly cropped IDs in the [WP-0131 diagnosis](../../research/WP-0131/findings.md). There were six exact isolated numbers at original line height. Prior cuts at x = 190 and 325 used fixed positions. Localization must find both sides of the same instance. A proposal is only a chance to read it. Compare the geometric hypotheses before spending any additional model budget.

## Population and separation

Use all 192 known synthetic WP-0113 pages, the 1,116 pixel-detected strips from WP-0130, every whitespace-delimited word including punctuation, all 444 order appearances, and all 30 appearances of repeated codes. The remaining 672 lines contain no order field. Synthetic development only. In preflight I verified PDF text and fixture lines agree, including CRLF breaks, and inspected the first page space positions. No candidate scores then. Require every pinned RGB page and detected line to reproduce. Geometry-only candidate code receives the ordered runs and line height specified in the assignment. No PDF metadata, OCR, target, absolute page coordinates or page identity.

For labeling alone, project the center of each PDF space advance to the bitmap using the actual horizontal page scale. Require a blank column between two contiguous ink runs there, the exact lexical sequence from the generator, no empty reference word and agreement of every original code with the prior known cuts. These checks make the reference an annotation of an already known upright layout, with no evidence on unknown fonts or field meanings. Pixel threshold below 128 as in WP-0130.

## Frozen comparisons

A run is a maximal nonempty contiguous horizontal interval of occupied columns. Align each word with its exact interval [i,j) of zero-based run indices in its line. Tightening that union both ways preserves exactly the desired thresholded ink on these disjoint columns. Endpoints outside the interval necessarily add or remove at least one occupied column. This is a deliberately exact token criterion, not a tolerance for antialiasing. A word with whitespace inside its semantic identifier or overlap in x breaks the premise.

Compare a fixed gap of at least 15 pixels, a scale-relative gap of at least 0.30 times the line ink height H, /005 local partition and /004 bounded interval alternatives. The two controls cut the same way at every qualifying gap. A single partition exposes disjoint segments. An alternatives list may overlap and incur extra work. Compute a descriptive union of the two advocated lists, counting each exact interval only once. No oracle chooses between lists. Unimplemented learned methods receive no score. Test each author's initial and revised proposal when source behavior changes. Save paired changes and any regression.

1. Unchanged runs on every line.
2. Double all run coordinates and H. This is an exact coordinate transform, not another raster or an independent sample. Measure mismatches against the original proposals. Homogeneous comparisons should have zero.
3. Squeeze only true interword gaps g to max(1, floor(g/2)). Keep all projected ink rectangles unchanged except x translations.
4. Widen only gaps inside a reference word by ceil(H/8). Apply this alone and together with squeezing. These adversarial interventions know the labels. No other feature is transmitted. They need not mimic the prevalence of real tracking or kerning changes.
5. On each order line move the two leading word blocks together to the end, leaving separators in their original slot order. Leave all other lines alone. This tests location assumptions. Stable run IDs do not survive rearrangement. The reference follows each printed occurrence.

## Denominators and decision

For each variant report exact code interval hits per 444, repeated hits per 30, all word hits per word count, total unique proposals, proposals outside the reference word set, proposals on non-order lines and prospective frame load. A miss, ambiguity without the exact interval or abstention scores zero for that reference. Multiple distinct alternatives touching an ID are not multiple successes. No inference means no recognized ID, precision on business fields, calibration, elapsed time or memory estimate. The exact-word proposal fraction is a geometric diagnostic. A correct word on a non-order line is not automatically a false business ID. Count candidates, do not label them orders.

Approximate downstream work using frames T = ceil(8w/h) for each unique tight crop of width w and height h in pixels. Sum T without batching or target information. Report overflows beyond the existing 1,024-frame input cap separately. This proxy excludes weight access, kernels, batching, global detection, selection and I/O. A width-two crop of height four requires four frames. Two copies of identical pixels on different lines count twice. The cost of a union is the sum less the shared intervals, so a union can increase coverage but never reduce work below either input in the absence of pruning.

Prefer the cheaper path on exact ties in coverage. Report absolute losses, the incremental gain and incremental frame cost of keeping alternatives, and where no tested geometric scheme can guarantee correctness. Do not select a universal operating threshold or promote a candidate from these controls. The next experiment must include field identification on distractors and explicit abstentions, compare fixed versus varied training and preserve a real reader baseline. No further fit or execution release.
