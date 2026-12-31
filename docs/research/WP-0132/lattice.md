# Which cuts survive a whole-line comparison?

**Thesis.** Keep a complete primary partition, then spend a bounded number of extra crops on ambiguous intervals that each belong to a plausible complete partition. One early cut can permanently destroy a word. Enumerating every interval costs quadratically many reader calls. The proposed compromise tests geometry only.

[WP-0130](../WP-0130/findings.md) shows how an upstream crop can already be missing pixels. [WP-0131](../WP-0131/findings.md) recovered 7/444 identifiers from sentences and 444/444 with template cuts and tight normalization. Even with sufficient CTC frames, 344 failed on the line. A tight isolated crop recovered it. The later chair check found 51 internal gaps at least 15 columns wide, including 21 inside 311. These failures motivate retaining alternate groupings and tightening vertically. Neither the known cuts nor the expected field type enter this rule. A geometry-robust line reader remains a serious rival because the template comparison changed both context and scale.

## A cost on partitions

A line of height $H>0$ pixels has $n$ tight rectangles $r_k=(l_k,t_k,r_k^x,b_k)$ for maximal occupied-column runs, numbered from zero. Ink is below 128. The integer bounds are half open, with $g_j=l_j-r_{j-1}^x>0$ blank pixels before run $j$ for $0<j<n$. Ordered vertices $0,\dots,n$ represent possible cuts. Edge $(i,j)$ covers runs $i$ through $j-1$ and has width $w_{ij}=r_{j-1}^x-l_i$. Its proposed crop takes the union's bounding rectangle, including the minimum top and maximum bottom. It never invents a cut inside occupied columns.

A local reference cuts when $g_j>H/4$. Make its preference additive with a signed cut cost $s_j=\max(-3H,\min(3H,3H-12g_j))$, and $s_n=0$. Minimizing the sum picks the same cuts apart from ties. Add a penalty for making a narrow fragment. The full integer score and dimensionless path objective are

$$
c(i,j)=s_j+2\max(0,H-2w_{ij}),\qquad
E(P)=\sum_{(i,j)\in P}c(i,j)/H.
$$

The starting assumptions are upright print with ordinary gaps about a fraction of line height, large gaps increasingly suggestive of cuts, and fragments narrower than half a line height less common. The cut reward saturates at half a height. The fragment penalty is at most two normalized units, so a narrow letter can still stand alone. Unlike an independent threshold, making one cut changes the attraction of a neighboring cut. These are transparent prior choices, neither measured probabilities nor estimates from a font or template. Uniform integer scaling multiplies every score by the same factor. Extra line margins, mixed font sizes or narrow standalone words can defeat the prior.

## Bounded alternatives with a certificate

For nonempty input, minimize integer cost on the acyclic graph. Let $F_0=B_n=0$ and

$$
F_j=\min_{i<j}\{F_i+c(i,j)\},\qquad
B_i=\min_{j>i}\{c(i,j)+B_j\}.
$$

Break ties by lower predecessor or successor index. Each path has a last edge, so induction proves the forward recurrence by optimal substructure. Reversing the argument proves the suffix recurrence. Follow predecessors from $n$ back to zero for `partition`, the one disjoint primary output. Empty input returns an empty list.

The minimum excess cost of requiring an edge is

$$
R(i,j)=F_i+c(i,j)+B_j-F_n\ge 0 .
$$

Every path using that edge has a prefix and suffix costing at least the indicated minima. Concatenating those minimizing paths with the edge attains the bound. An edge qualifies when $2R\le3H$. This tolerates half the maximum evidence for one cut. With no active fragment penalties the ambiguity band for a single cut is $H/8\le g_j\le3H/8$. A zero margin retains only optimal ties. Increasing the margin can admit incompatible cuts.

1. Preserve every qualifying edge of the two shortest-path forests, one predecessor and one successor per nonterminal vertex in the respective direction. Their union has at most $2n$ edges and contains the primary path.
2. Fill the remaining slots up to $3n$ with qualifying nonforest edges ranked by increasing $(R,j-i,i,j)$. Shorter spans win tied excess to favor lower crop cost by run count, an imperfect proxy for pixels.
3. Return the primary path first, then every remaining distinct interval in that rank order. A caller wanting one answer takes only the primary path. Alternatives are diagnostics or possible substitutions that require choosing a coherent path later.

**Guarantee.** Every emitted interval has a complete witness path consisting entirely of emitted intervals with excess at most $3H/2$. Its best prefix and suffix use forest edges. Each of those edges has excess no greater than the cost excess of this witness by minimality, so it also qualified and was retained. This gives joint feasibility *per interval*. Two overlapping alternatives cannot both be owned by one partition. Even an arbitrary path of qualifying edges can exceed the margin, so recheck total cost if choosing a replacement.

## Worked example and impossibility

For a synthetic $H=40$, widths $(22,10,24,26)$ and successive gaps $(12,11,16)$, cut scores are $(-24,-12,-72)$. Cutting at every gap incurs 40 for the second run alone and totals $-68$. Joining the two middle runs yields $-96$, the optimum. Joining the first two instead yields $-84$, excess 12. Both groupings survive the margin of 60. If the narrow second run is genuinely a separate word, the primary is wrong. Alternatives preserve its singleton at excess 28.

Now take six width-24 runs at height 40 with all gaps 10. Every partition costs zero. All 21 intervals can occur in an optimal partition but only 18 fit the budget. Even an ideal geometric ranker with this cap can lose a true word. More fundamentally the same two boxes can depict a spaced word or two separate fields. Geometry alone cannot identify the intended meaning. Touching words can collapse to one run and remove the required vertex altogether.

## Cost and the smallest decision

The [implementation](lattice132.py) evaluates $O(n^2)$ edges, with $O(n^2\log(n+1))$ worst-case time for bounded heap selection and $O(n)$ working records, excluding input bit lengths. No model or GPU is needed. For example, 80 runs imply 3,240 possible intervals but at most 240 crops. Overlap can still multiply reader work. Count candidates, total prepared columns, rejected widths and latency separately. For the [prototype reader](../WP-0130/reader.md), even 16 crops at width 4096 have 32 MiB in the first FP32 feature tensor alone. Stream small equal-width groups. No guarantee of 16 GB fit or wall speed follows. Long or fragmented lines need a separately tested resource policy.

Compare primary, bounded alternatives and a local hard partition on identical detected lines. Require exactly matching tightened word boxes before looking at labels. Count every printed word occurrence once, report all 444 identifier occurrences separately, and preserve repeated positions. Missing, clipped, merged, invalid or abstained cases receive zero recovery credit. Count unique spurious intervals and report additional recoverable words per additional crop. The bounded design fails to justify its extra proposals if they recover no additional exact words over its primary, or a local partition matches or exceeds recall at equal or lower crop cost. A constructed test varies the internal gap across the two neighboring gaps with ground-truth grouping held fixed, then changes the intended grouping at identical geometry.

Proposal recall is an upper bound for a chooser constrained to these crops. A separate semantic selector would need to choose nonoverlapping owners, resolve roles and handle abstention before normalized reading can earn end-to-end credit. Compare a fitted crop reader with a geometry-augmented whole-line reader on unseen layouts under matched supervision before any deployment claim.

First-round design at [assignment](../../coordination/WP-0132/assignment.md) revision `6d683ed0239c3705e87cf024c0ca2409b54e1335`. The script uses synthetic boxes only. It enumerates every partition of short examples and checks optimality, retention, scaling and witness coverage. Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0132/lattice132.py` with one CPU thread.
