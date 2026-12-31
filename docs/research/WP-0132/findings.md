# Which pieces of a line should the reader see?

**Compare two segmentations against a simple height-relative cutoff before investing in a neural locator.** Use one whole-line partition as the default. Retain the other partition only where it disagrees. Inspect page context before committing any field, and keep a whole-line control trained on varied character heights in the next study. Agreement on whitespace cannot certify a field.

The scientific question is whether we can locate a tight word without knowing its address. [WP-0131](../WP-0131/findings.md) got 7/444 IDs inside sentences. Isolated at original line height the same reader got 6/444, and vertically tightened it got 444/444. That last test already knew where the second word began and ended. Here two geometry algorithms receive just ink rectangles, with no text, positions of known fields, labels or reader. The optimized Baidu baseline on [its own branch](https://github.com/jackgumpe/eledgercare/tree/023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad) stays in place.

[Explore the measured cuts and costs](compare.html) in a local browser. Start with 319. The global primary cuts off the last digit. Try widening the internal gaps and compare both paths with the 30% control.

## The operating choices

| Tier | Method | What it buys | What defeats it |
| --- | --- | --- | --- |
| 0 | Fixed or height-relative whitespace | Fast control with no fitting | A space narrower than the cutoff or a wider gap inside 311 |
| 1 | Share the scale of nearby ink | One linear scan, one owner per run | Small marks and mixed sizes can reverse the ordering |
| 2 | Minimum-cost partition over the line | A complete path, with an explicit cost for splinters | The wrong geometric prior can still merge words |
| 2, selective | Keep two paths only where they disagree | Cheap alternatives on separated print | Both paths can share a mistake |
| 3 | Budgeted lattice of alternative paths | More chances to recover uncertain words | Extra crops and mutually incompatible correct fragments |
| 4 | Learned column boundaries plus full-resolution contact | Can represent cuts inside a run | Requires masks and a comparison against a deterministic contact rule |
| Independent alternative | Train the line reader with varied digit height, offset and spacing | May read intact lines without word segmentation | Cannot restore missing print or impossible alignments |

These are alternatives at different costs. Field identity and unique ownership are separate decisions across every tier.

## The measured trade

We checked every pinned page and line, then annotated word boundaries from the source PDF’s spaces, separately from the algorithms. The [protocol and equations](../../coordination/WP-0132/plan.md) fix the 192 pages, 1,116 single-column lines, 40,742 ink runs, 9,680 whitespace tokens, 444 ID appearances and 30 appearances of repeated values. An exact hit includes the entire right run interval and no other ink. Extra means a proposal matching no reference word. Frames total ceil(8w/h) over unique crops with width w and height h in pixels, the output frame count of the WP-0130 reader, four prepared input columns per frame. This is a workload proxy. We did not run the reader. Every hit on an ID uses its reference label for scoring only.

| Unmodified register | ID crops / 444 | Words / 9,680 | Extra | All crops | Frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed gap ≥15 px | 393 | 9,629 | 102 | 9,731 | 197,121 |
| Gap ≥0.30H | 439 | 9,635 | 30 | 9,665 | 197,249 |
| Local, initial | 444 | 9,330 | 175 | 9,505 | 197,230 |
| Local, revised | 444 | 9,494 | 93 | 9,587 | 197,247 |
| Global primary | 441 | 9,677 | 6 | 9,683 | 197,210 |
| Global alternatives, initial | 444 | 9,680 | 9,663 | 19,343 | 444,236 |
| Global alternatives, revised | 444 | 9,680 | 9,616 | 19,296 | 443,022 |
| Two primary paths, exploratory | 444 | 9,680 | 99 | 9,779 | 200,159 |

The fixed control retained 28/30 repeated appearances. All other rows retained 30/30. The local revision gained 212 words but lost 48. It **failed its own all-word test** against the fixed rule despite recovering every ID. The primary global partition missed just three words, all IDs. Spending another 9,613 crops on its revised alternatives made those three available at 2.25 times the primary frame count. No line equaled its exact reference proposal set in that pool because of extras. The union of the local output with the entire revised pool added nothing here. No crop overflow occurred.

### Stress the reason the method works

These are controlled coordinate perturbations of the same labeled runs. They test mechanisms and do not sample new scanned pages. Below are exact ID opportunities per 444.

| Geometry | Fixed | Height-relative | Local revised | Global primary | Initial pool | Revised pool | Two paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 393 | 439 | 444 | 441 | 444 | 444 | 444 |
| Double all coordinates | 352 | 439 | 444 | 441 | 444 | 444 | 444 |
| Move order and code to end | 393 | 439 | 444 | 441 | 444 | 444 | 444 |
| Widen gaps inside words | 208 | 393 | 393 | 393 | 441 | 393 | 393 |
| Halve gaps between words | 0 | 0 | 0 | 0 | 46 | 24 | 0 |
| Both spacing changes | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Moving the order block preserves the ID scores but reduces revised local word coverage from 9,494 to 9,344. The gain over the initial local rule shrinks from 164 to 12 words. Neighbors changed. The fixed control changed its partition on all 1,116 lines under doubling. The scale-relative approaches changed none. Under wider internal gaps, the simple height-relative control beat both individual revised partitions on all-word coverage, 9,557 versus 9,286 and 6,591. With compressed spaces, the initial pool contained 3,969 exact word intervals but only 2,041 were jointly attainable on allowed paths. Budgeting cut 3,062,114 estimated frames to 477,605 and cost 22 identifier opportunities. Both outcomes matter.

### An exploratory compromise after the comparison

I [froze the primary results](https://github.com/jackgumpe/eledgercare/commit/c908ae80b78e96c8b76fd8a8cecc56b9320feff3) before trying [this additional arm](disagree132.py). Retain just the local and global primary intervals. Between consecutive boundaries they share, choose one complete segmentation. A block with two alternatives must be decided as a unit. Distinct blocks meet at the same cuts, so concatenation preserves exactly one owner per run. The best possible number of exact words under these restrictions is the sum over blocks of the larger of the two exact-word counts. Each block can attain its own maximum independently, and no assignment can exceed their sum. This ceiling sees the labels. As the [mathematics reviewer](../../agent-reports/eld-math-reviewer/WP-0132/002_2026-12-31_review_eld-math-reviewer.md) observed, the fields count asks only whether an exact interval exists for each ID. The joint statistic maximizes words. These are different objectives. If the joint ceiling is below the number of individually available words, an ID hit need not survive on a word-maximizing path.

For example, if the choices are [0,1)+[1,4) or [0,3)+[3,4), both endpoint words [0,1) and [3,4) are available but no choice returns both. On the unmodified register the two paths disagreed on 96 blocks across 94 lines. Their compatible ceiling reached all 9,680 words with only 96 extra candidate crops beyond the global primary and 2,949 extra frames (1.50%). There is no evidence yet that a selector can realize that ceiling. The 672 non-order lines still generated 4,731 candidates. After squeezing, both paths agreed and were wrong on 1,067 lines, including 395 missed fields. **Disagreement can prioritize effort. Agreement cannot authorize a read.**

### How expensive is keeping both paths?

The [systems reviewer](../../agent-reports/eld-owner-probe/WP-0132/001_2026-12-31_review_eld-owner-probe.md) challenged the cheap-fallback interpretation. The comparison below divides two-path frames by global primary frames and subtracts one. An intact line takes ceil(8w/h) frames. The whole-line reference directly sums all 1,116 recorded T values in [WP-0130](../WP-0130/evidence.json), 182,389. On the original print the two-path total is 9.74% above whole-line reading, before any selector.

| Geometry | Lines with disagreement / 1,116 | Global primary frames | Two-path frames | Added |
| --- | ---: | ---: | ---: | ---: |
| Original | 94 | 197,210 | 200,159 | 1.50% |
| Move order | 169 | 197,210 | 203,281 | 3.08% |
| Widen internal gaps | 1,107 | 238,711 | 342,808 | 43.61% |
| Halve word gaps | 49 | 169,868 | 179,182 | 5.48% |
| Both changes | 1,110 | 222,854 | 424,300 | 90.39% |

With wider internal gaps, the two paths offer 9,520 words and 393 IDs. The 30% control offers 9,557 words and the same 393 IDs at only 237,086 frames. That control beats the combination here. With both changes the combination costs almost twice the primary and recovers no word. Treat the cost and error profiles as a reason to test a fixed budget and an intact-line fallback, never as a claim about wall time or broad superiority.

## What survived the exchange

All three first positions were committed before any cross-reading. [The local researcher](local.md), [global partition researcher](lattice.md) and [learned geometry researcher](learned.md) then challenged each other. The following is the chair’s reconstruction of the six objections. These linked handoffs supply the full derivations, assumptions and original pins. No one changed their candidate after seeing measured register scores.

**1 · Trust one neighborhood.** For neighboring runs of heights a and b in a line of height H, in pixels, the [first local rule](https://github.com/jackgumpe/eledgercare/blob/b43a48d0159cd57c324cd1d44634cdc2cdc7f801/docs/research/WP-0132/local.md) estimates scale s = (a + b + min(H, 1.5 max(a,b)))/3. Split blank width g when g/s ≥ 0.4. Scaling all coordinates by the same positive integer cancels in the ratio. A single scan returns at most n words for n runs.

- The global researcher reversed the intended ordering with H=68, heights (50,50,37) and gaps (22,21). The true break scores 22/56, below 0.4. The internal gap scores 21/(155/3), above it. Changing just the threshold cannot split only the first.
- The learned researcher used H=12, heights (12,2,2,12) and three one-pixel gaps. Two short internal marks make the middle gap look like a word separator.

Revision by eld-decoder-systems. For 1/3 < g/s < 1/2 borrow scales from immediate neighboring gaps below 1/2, then compare with 0.4 times the shared mean. This produces a common threshold of 323/15 ≈ 21.53 in the first case, so 22 cuts and 21 joins. It protects the small marks too. The opposite labeling at identical geometry still loses. Neither a proof of coverage nor a fix on two fixtures implies better register performance.

**2 · Keep a few complete alternatives.** The [first global design](https://github.com/jackgumpe/eledgercare/blob/a3ce279b3902c572f3110c2b3afa73634dd45e7c/docs/research/WP-0132/lattice.md) uses a directed acyclic graph over the n+1 run boundaries. A possible word [i,j) of tight width w has cost 2 max(0,H−2w) plus the right-edge cost clip(3H−12g,−3H,3H), zero right-edge cost at line end. This prior discourages narrow fragments. It can also swallow a real short word. With prefix and suffix minimum costs F and B, edge regret is R = F(i)+cost(i,j)+B(j)−F(n). Concatenating their minimizing paths proves this is the smallest increase forced by that edge. Keep candidates with 2R ≤ 3H under a budget.

- The local researcher used four width-24 runs, H=40 and gaps (14,16,14). Optimum −168. Each required two-run word costs only 48 more alone. Taking both costs 96 more, above the 60 allowance. Two individually available words yield at most one hit on a permitted path.
- The learned researcher used 80 width-24 runs and uniform 10-pixel gaps, H=40. A limit of 3n proposals still let just the original prefixes cost 21,904 reader frames against a primary 542. An interval count cannot enforce a compute budget.

Revision by eld-rd-carbon. Always retain the primary path. Admit the new edges of a complete witness together or skip all of them. Extra frames are capped at twice the primary frame sum with each primary contribution capped at 1,024. On the tied example the additions cost 1,069 frames. Some plausible words disappear. Score a single admissible path separately by the [joint recurrence](../../coordination/WP-0132/plan.md#added-before-scoring-after-the-adversarial-exchange). This ceiling uses the answer key. It cannot pick the right path in service.

**3 · Learn an interior cut.** The [first learned proposal](https://github.com/jackgumpe/eledgercare/blob/bf01e7334aab1565c5c54cc4f131e8e4a5ccf186/docs/research/WP-0132/learned.md) pools each column into 32 bands. Seven dilated convolution layers score a cut before an occupied column. It could separate touching words with no blank column, something a whole-run algorithm cannot represent.

- Independently, the local and global researchers changed just one pixel in four-column images. In a 64-row image, two middle dots at rows (30,30) and (30,31) have identical pooled inputs. At 128 rows, (60,60) and (60,63) also collide. With opposite truths a classifier that only sees the means must fail at least half the time on a balanced pair.

Revision by eld-field-geometry. Add a bit z for horizontal contact before pooling. A logit of 1−2z separates those two examples. A diagonal stroke (60,61) and separated (60,63) still collide. First compare a deterministic contact rule and the proposed learned head with and without z. Require a gain on touching print without a regression on separated print at matched cost. No learned method has a measured score in this study.

## From a crop to a field

A box cannot distinguish an order number from another three-digit value. The [FUNSD study](https://arxiv.org/abs/1905.13538) treats entity linking as a task alongside detection and recognition. [CRAFT](https://arxiv.org/abs/1904.01941) motivates testing local character affinity for joining text. [RARE](https://arxiv.org/abs/1603.03915) illustrates a separate learned rectification step. These are precedents, with no transfer of performance claims, labels or model weights.

I would score a **structured choice** after localization. For each detected line allow a null output. Choose one path per disagreement block. An anchor is a recognized label such as Order. A candidate value is a span of one or more consecutive words on the chosen path. Select a set M of anchor–value pairs, with each anchor used at most once and every source run used by at most one selected link and in only one role. A run cannot serve as both anchor and value. Restrict eligible pairs to the document profile. For fixed observed pair features x (text, position and alignment), define L = p(x | correct pair) / p(x | unlinked pair). The null pairs a candidate anchor with an unrelated value or a distractor where the field is absent. Learn those densities on separate training families and freeze the null sampling and penalty λ on validation data. For positive densities maximize the sum of log L minus λ over selected links. Leaving either endpoint unlinked contributes zero. The empty choice is admissible. Count ambiguous ties as abstentions. This additive score is a proposal, not a calibrated joint probability. Its adequacy must be measured when candidates and errors are correlated.

For one anchor and two incompatible values with hypothetical scores 4 and 3 after penalty, independent thresholding accepts both. The exclusive maximizer chooses 4. If location and text evidence are identical for two possible true assignments of opposite labels, a symmetric prior gives at most half correct without another cue. Abstaining avoids a duplicate but counts as a miss. Duplicate printed values at different positions have different ownership keys and may both be correct. For a bounded, one-anchor grammar avoid enumerating all 2ᴮ paths through B ambiguous blocks. Keep the best prefix score for each parser state at each shared boundary. Given a complete state q encoding the pending anchor and any needed alignment features, a branch e induces a transition to q′ and an additive score w(q,e). Update V(b+1,q′) with the maximum of V(b,q)+w(q,e), starting at zero in the empty state and negative infinity elsewhere. Preserve tied distinct assignments for abstention, not duplicate paths to one assignment. The proof uses the last transition. Two prefixes with the same sufficient state have identical continuation options, so a lower scoring prefix cannot improve the best final score. For bounded state count Q and constant work per transition this costs O(BQ) with two branches per block. If distant evidence or arbitrary cross-links invalidate state sufficiency, this bound does not apply. Report every pruned candidate.

## Geometry-aware training as a competing explanation

The reader saw tight digits but lacked varied numeric runs inside sentences with descenders. Tightening a 51-row number inside 68 rows raises its nominal prepared height from 24 to 32. That intervention also changes horizontal resampling. A second explanation is distribution mismatch in the reader. Test both with the [matched design and exact CTC objective](learned.md), retaining historical weights as a separate control. Neither a fit nor an execution is authorized here.

1. On fresh synthetic lines vary digit height and offset independently from word spacing. Include ordinary gaps, compressed gaps and touching text, distractor numbers, a moved or absent anchor, deliberate repeats and no-ID pages. Reserve unseen font and template families. Keep all copies of a family together.
   Score two explicit strata. On the canonical stratum retain /006’s fixed initial Order parser and exact three-digit rule. For moved-anchor and decoy challenges evaluate a separate position-independent rule on every arm, searching all token positions for a unique Order followed by three ASCII digits. Zero matches return null and multiple distinct matches abstain. A moved target is a deliberate negative control for the fixed parser. Do not pool a parser change with a localization gain.
2. Compare the same sentence texts, initialization, update budget and labels with fixed geometry versus varied geometry. Both models see sentences. Use unchanged examples half the time in the varied arm, relative digit heights 0.65–1, offsets, margins, spacing and resize phase. Record the frequency of infeasible target alignments. Do not drop them at evaluation.
3. Cross both training conditions with whole-line reads and the same frozen crop proposals and selector. Also include the previous reader, reference cuts and a deterministic contact rule for diagnosis. Allocate a learned locator only if it can address a demonstrated boundary deficit. Keep inference within the one 16 GB target, with the existing 12 GiB reserve criterion measured separately. Count annotation and runtime costs separately.

Let A(v,f) be exact ID appearances divided by all true appearances under training condition v and input form f. Define D = [A(varied,line)−A(fixed,line)] − [A(varied,crop)−A(fixed,crop)]. D > 0 means geometry variation helped the line path more than the crop path, not that the line path won. Use the [worked interaction example](learned.md) and report absolute scores, paired gains and losses, exact pages, extra IDs on negative lines, wrong ownership, abstentions and loaded time per page. Every missed, wrong or rejected appearance loses credit. Compare complete pages with no extras. Prefer varied whole-line reading only if it improves on matched fixed training and at least matches the crop path on identifiers and exact pages without more false positives or time. If reference cuts work while automatic cuts fail, localize the failure before spending more on the reader.

## Reproduction

[Plan](../../coordination/WP-0132/plan.md) · [Assignment](../../coordination/WP-0132/assignment.md) · [Primary counts](results.json) · [Exploratory counts](disagreement.json). Extraction freeze a586137e9049b744682051dcf5441410ff9bc446. Scoring freeze 108663b3941f9099e17e10ad5b729a4da70252c2. Additional comparison 07575c5468d993fa4fa4e3f27fa5ffb3467c35e9. The three initial proposals and final handoffs are preserved with authorship. The chair owns the rubric, synthesis, hypothetical linking rule and two-path experiment.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
z=docs/research/WP-0132
python3 -I -B -c 'import json,sys; assert sum(len(json.loads(line)[3]) for line in open(sys.argv[1])) == 40742' "$z/runs.jsonl"
python3 -I -B "$z/local132.py"
python3 -I -B "$z/lattice132.py"
python3 -I -B "$z/learned132.py"
python3 -I -B "$z/compare132.py" check
python3 -I -B "$z/disagree132.py" check
/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B "$z/extract132.py" verify
```

Only the last command requires the project’s pinned rendering environment. Standard library checks replay columns and labels from runs.jsonl. The final command verifies those columns against the exact rasters and PDF. No new OCR, training, GPU run or product change.
