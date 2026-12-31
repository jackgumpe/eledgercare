# Can a local gap rule preserve word crops without competing reads?

**Try one hard partition first.** Adapt the gap threshold to the heights of
the adjacent ink and limit the effect of remote tall marks. This buys linear
work, exclusive ownership and a bounded number of crops. It gives up all
recovery from a wrong boundary. Retain this approach only if exact word
coverage survives that choice.

[WP-0130](../WP-0130/findings.md) isolated 1,116/1,116 whole lines on one
register. [WP-0131](../WP-0131/findings.md) read 7/444 identifiers in
sentences and 444/444 on vertically tight cuts at known positions. For 344
a full-height digit crop read “x” and the centered crop read “3”. Cutting
horizontally alone is insufficient. A separate chair check found that
cutting at every gap of at least 15 pixels would split 51 identifiers,
including a 21-pixel internal gap in 311. The published flanking gap ranges
were 22–23 and 26–38. These development observations motivate the test.
They do not establish universal cutoffs or horizontal localization as the
only explanation. Training on varied geometry may still solve the line task.

## Original decision and retained scale

For a detected upright line of height H pixels, let run i be a maximal
contiguous group of columns with ink below 128, represented by its tight
integer box (lᵢ,tᵢ,rᵢ,bᵢ) with right and bottom excluded. Index runs from
zero in increasing x. At a gap before i, define a and b as the preceding
and current ink heights, and g = lᵢ − rᵢ₋₁ > 0 as the blank width. Use

    c = min(H, 3 max(a,b)/2)
    s = (a + b + c)/3
    split iff g/s ≥ 2/5
          iff 15g ≥ 2(a+b) + min(2H, 3 max(a,b)).

Two local votes adapt to font size. The line height supplies a third
scale cue when one side is short. Capping it at 1.5 times the taller
neighbor bounds its influence. If a = b = h, the threshold ranges from
0.4h to 7h/15 regardless of how large H becomes. The cap is a design
choice. Two adjacent punctuation marks can both underestimate local scale.

The cutoff assumes typical within-word ratios at most 1/3 and between-word
ratios at least 1/2. These are hypotheses. To maximize symmetric relative
tolerance e in the **ratio**, balance (1+e)/3 = (1−e)/2. This gives
e = 1/5 and cutoff 2/5. A smaller relative error keeps both classes on the
correct sides under those assumptions. No larger tolerance can separate
both endpoint intervals. At equality split, so a within-word boundary can
fail at exactly 20% error. No probability calibration or observed margin
is claimed. This tolerance proof covers the original pairwise cutoff.
The revision below retains the cutoff on its chosen scale, but the scale
can now change discontinuously with neighboring evidence.

## Revision after the reciprocal challenge

The [initial rule](https://github.com/jackgumpe/eledgercare/blob/b43a48d0159cd57c324cd1d44634cdc2cdc7f801/docs/research/WP-0132/local.md)
trusted adjacent heights at every gap. Both objections defeat that premise.
I now assume a shared typographic scale is informative over up to four
successive runs, unless a clear gap intervenes.

**Final rule.** Compute uᵢ = 6sᵢ from the original pair at each gap i.
Join if 18gᵢ ≤ uᵢ (ratio at most 1/3), split if 12gᵢ ≥ uᵢ (at least
1/2). Otherwise form Nᵢ from i and each existing gap j immediately before
or after i for which 12gⱼ < uⱼ. Use their original scales once, without
recursion. Split exactly when

    15gᵢ |Nᵢ| ≥ Σⱼ∈Nᵢ uⱼ.

This is the original 2/5 threshold using the arithmetic mean of contributing
scales. It minimizes the sum of squared distances to those scales, since
the derivative in the shared scale is twice the count times its deviation
from their mean. Equal reliability is a hypothesis. Two gaps with the
same neighborhood now use the same threshold. A smaller gap cannot split
while a larger one in that pair joins if both are ambiguous. Decisions
outside the uncertain band are unchanged. At most three scale evaluations
per decision preserve linear work and constant extra storage. Reflection
reverses the answer because both neighboring gaps receive equal treatment.
Uniform integer scaling preserves every comparison and neighborhood.

**/004, eld-rd-carbon, on reversed evidence.** For H = 68, heights
(50,50,37) and gaps (22,21), the original test joins 330 < 336 and splits
315 ≥ 310. No scalar threshold on the original ratios can select the
larger gap alone, since 22/56 < 21/(155/3). I accept sharing the scale.
Both gaps are ambiguous. Their mean scale is 323/6, giving threshold
323/15 pixels. Only 22 splits, recovering [0,1), [1,3). If the correct
label were [0,2), [2,3), the same revision would lose both previously
correct words. Even the reversal can return. Extend the heights to
(68,50,50,37,2), gaps (3,22,21,3). The two central decisions now compare
990 < 1018 and 945 ≥ 835. Different neighborhoods invalidate the common
threshold argument. I decline global sharing because it would couple
unrelated font sizes.

**/006, eld-field-geometry, on tiny marks.** With H = 12, heights
(12,2,2,12) and unit gaps, original u values (52,14,52) split the middle
only. I accept the height correction. The middle now joins since 45 < 118.
Unconditional averaging would also merge two truly separate tiny words
when the flanking gaps are six. Excluding those clear gaps leaves 15 ≥ 14
in the middle and all four runs separate. With flanking gaps four the
same small-font boundary is lost again. Neither ownership nor font size
is identifiable from these boxes alone. These tested failures prevent
claiming dominance. Compare the revised and original rules on matched
mixed-size neighborhoods before expanding the mechanism.

## Partition invariant

Append [start,i) at each cut, reset start to i and append the remaining
nonempty suffix. The emitted prefix and pending suffix are disjoint and
cover all visited runs by induction. Thus n positive runs give between
one and n distinct candidates with total run length n. Empty input gives
none. Every true word is recovered if it occupies a consecutive run
interval, no run straddles a word boundary and the inequalities separate
all gaps correctly. A false cut loses one word and a false join can lose
two or more. Touching words in one run are unrecoverable by this interface.

[The implementation](local132.py) uses O(n) integer operations and O(1)
working words beyond the input and output at fixed coordinate precision.
It uses no device memory. For a 16 GB card, downstream compute still
depends on crop widths, padding and batches. A fragmented line can incur
n reader calls. No speed or memory fit for a reader follows.

## Constructed controls and failure

For H = 68, heights (38,50,50,50,50) and gaps (22,9,21,26), the integer
pairwise comparisons are 330 ≥ 312, 135 < 336, 315 < 336 and 390 ≥ 336.
Sharing changes the first threshold from 312 to 324 in these units,
leaving all decisions intact. Both rules yield
[0,1), [1,4), [4,5). A fixed 15-pixel separator breaks the middle word.
These invented boxes illustrate the published 311 concern. They are not
its measured geometry. With H = a = b = 50, the same internal gap 21
exceeds 20 and splits. Conversely, H = 68 and a = b = 50 join a true
22-pixel boundary. Adjacent scales must carry information.

Multiplying all coordinates and H by the same positive integer multiplies
both sides of each comparison equally. At height 10 two width-eight runs
with gap four split. Compress only x by 3/4 and gap three joins. Removing
one white column by rounding also joins. Even at fixed scale the original
two boxes can denote a widely spaced single word or two words. Identical
observations force one deterministic answer, wrong in at least one world.

## Smallest decision test

Compare against the fixed 15-pixel rule on identical runs. Measure exact
interval matches one-to-one over **all** printed word occurrences, plus
unmatched proposals, candidate count and errors on the repeated identifier
subset. Charge omitted or deferred truth as misses. On the known register
the local rule must recover more intact identifiers than the fixed rule
without reducing all-word recall or increasing unmatched proposals.
Failure of either safeguard or no identifier gain defeats this preference.
A strict rival that recovers additional lost words motivates measuring the
cost of alternatives. Test mixed heights and x-only compression separately
on fresh paired layouts before claiming transfer.

Tighten each candidate on both axes before any later normalization. This
stage emits every span without semantic labels or abstention. A later
selector must distinguish identifiers from other numbers, read accepted
crops and assign each occurrence once, preserving legitimate repeats.
A correct proposal earns no recognition credit. Compare eventual end-to-end
field outcomes with an unchanged reader and a geometry-trained whole-line
reader, charging wrong selections and extras. No OCR or fitting here.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0132/local132.py`.
The controls use synthetic boxes and a rational reference only. The
exchange tests include opposite labels, dissimilar neighboring fonts and
a residual reversal. These are adversarial design checks, not independent
review. Development
sources and [assignment](../../coordination/WP-0132/assignment.md) are at
`6d683ed0239c3705e87cf024c0ca2409b54e1335`.
