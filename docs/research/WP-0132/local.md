# Can a local gap rule preserve word crops without competing reads?

**Try one hard partition first.** Adapt the gap threshold to the heights of
the adjacent ink and limit the effect of remote tall marks. This buys one
pass, exclusive ownership and a bounded number of crops. It gives up all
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

## One decision per gap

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
is claimed.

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
comparison is 330 ≥ 312, 135 < 336, 315 < 336 and 390 ≥ 336. This yields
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
The controls use synthetic boxes and a rational reference only. Development
sources and [assignment](../../coordination/WP-0132/assignment.md) are at
`6d683ed0239c3705e87cf024c0ca2409b54e1335`.
