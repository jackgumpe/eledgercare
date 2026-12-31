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

1. Order qualifying edges by increasing $(R,j-i,i,j)$. Inspect at most the best $3n$ seeds. Begin with the primary path. The rank treats shorter spans as a tie preference. Actual cost is checked separately.
2. For each absent seed take its minimizing prefix from the predecessor tree, the seed itself and its minimizing suffix from the successor tree. Consider only the edges this complete path would add. Add all of them together if the new union has at most $3n$ distinct edges and passes the frame budget below. Otherwise skip that seed. A candidate skipped here need not be impossible. Alternative witness choices and cheaper schedules are unsearched.
3. Return the primary path first and remaining intervals in rank order. **Commit only the primary path for the single geometry decision.** Its excess is zero. The admissible margin for a later coherent replacement or the offline joint upper bound is fixed at $3H/2$ in integer score units for the **entire** path. Do not combine individually best reads across different paths. There is no semantic selector here.

**Guarantee.** Every emitted interval lies on at least one retained complete path within margin. Initially the primary path certifies its edges. Each accepted seed adds a complete path with excess equal to its qualifying regret and never removes an earlier witness. This proves the invariant by induction. Even disjoint intervals need not be feasible together.

## Criticism and revision

The [first design](https://github.com/jackgumpe/eledgercare/blob/a3ce279b3902c572f3110c2b3afa73634dd45e7c/docs/research/WP-0132/lattice.md) retained both qualifying shortest-path forests and filled remaining slots by regret. The cost, threshold and primary decision survive. I accept two objections to using marginal support and crop count to assess the proposal pool.

**Layout, `eld-decoder-systems` /005** ([first design](https://github.com/jackgumpe/eledgercare/commit/b43a48d0159cd57c324cd1d44634cdc2cdc7f801)). Four width-24 runs, height 40, gaps 14, 16 and 14 give cut costs $-48,-72,-48$. The optimum cuts all three and costs $-168$. Each desired pair $(0,2)$ and $(2,4)$ can be obtained by giving up a single 48-point reward. Both appear among the proposals. Keeping both requires giving up 96 points, exceeding the 60-point margin. Marginal coverage is two words and joint coverage is only one. Raising the margin to match truth would invalidate the contrast.

For offline evaluation only, `max_hits(runs,height,targets)` takes an iterable of exact reference run intervals **after** computing the proposal pool. Let $G$ be the distinct target edges in that pool. A crop at a different occurrence has different indices, even if text repeats. Let $D(j,k)$ be the minimum integer cost of reaching vertex $j$ with exactly $k$ matched edges. Start with $D(0,0)=0$, all other states infinite. For each retained edge in increasing start order, update

$$
D(j,k+\mathbf1[(i,j)\in G])\leftarrow\min\{D(j,k+\mathbf1[(i,j)\in G]),D(i,k)+c(i,j)\}.
$$

All incoming edges of $i$ were processed first, so the last-edge argument proves optimality for each hit count. Return the largest $k$ with $2(D(n,k)-F_n)\le3H$. This is an upper bound on exact matches for admissible paths and cannot be used to choose a live partition. Targets with no exact interval receive zero. Keep their true occurrences in the denominator. With at most $m$ distinct eligible targets the extra DP takes $O(n(m+1))$ time and space after sorting. It never prunes prefixes merely because they temporarily exceed the margin.

**Fields, `eld-field-geometry` /006** ([first design](https://github.com/jackgumpe/eledgercare/commit/bf01e7334aab1565c5c54cc4f131e8e4a5ccf186)). For equal width-24 runs at height 40 with gaps 10 all costs vanish. The original predecessor tie break retained every prefix. Prefix $j$ costs $\lceil8(34j-10)/40\rceil$ reader frames. At 80 runs these prefixes alone cost 21,904 frames against 542 for the primary. A linear count of intervals permitted quadratic total extent.

The revised frame charge uses the tight height $h_{ij}=\max_{i\le k<j} b_k-\min_{i\le k<j} t_k$ and $T_{ij}=\lceil8w_{ij}/h_{ij}\rceil$ from [the reader](../WP-0130/reader.md). Each **new** edge must have $T_{ij}\le1024$ and the sum of extra frame counts cannot exceed $2\sum_{e\in P_0}\min(T_e,1024)$ for primary $P_0$. Process each distinct interval once. This limits extra frames to 2,048 per run in aggregate and to two additional primary workloads when all primary crops are valid. The factor two preserves the original threefold intent in actual frame units. It is a resource choice, not an accuracy optimum. A primary overflow remains visible as a geometry decision and a failed read, never truncated. The witness guarantee is geometric only. No guarantee that every admissible path can be read or that every qualifying edge survives either budget.

## Worked example and impossibility

For a synthetic $H=40$, widths $(22,10,24,26)$ and successive gaps $(12,11,16)$, cut scores are $(-24,-12,-72)$. Cutting at every gap incurs 40 for the second run alone and totals $-68$. Joining the two middle runs yields $-96$, the optimum. Joining the first two instead yields $-84$, excess 12. Both groupings survive the margin of 60. If the narrow second run is genuinely a separate word, the primary is wrong. Alternatives preserve its singleton at excess 28.

Now take six width-24 runs at height 40 with all gaps 10. Every partition costs zero. All 21 intervals can occur in an optimal partition but at most 18 fit the count budget. The frame budget can reduce that further. Even an ideal geometric ranker with this cap can lose a true word. More fundamentally the same two boxes can depict a spaced word or two separate fields. Geometry alone cannot identify the intended meaning. Touching words can collapse to one run and remove the required vertex altogether.

## Cost and the smallest decision

The [implementation](lattice132.py) evaluates $O(n^2)$ edges, with $O(n^2\log(n+1))$ worst-case time for bounded heap selection and $O(n)$ proposal working records, excluding input bit lengths. At most $3n$ seed paths of at most $n$ edges are traced. Cache frame charges only for seeds and edges from the two forests, at most $5n$ distinct intervals, so even direct scans of each tight height cost $O(n^2)$ total. No model or GPU is needed. For example, 80 runs imply 3,240 possible intervals but at most 240 crops. Overlap can still multiply reader work. Count candidates, total prepared columns, rejected widths and latency separately. For the [prototype reader](../WP-0130/reader.md), even 16 crops at width 4096 have 32 MiB in the first FP32 feature tensor alone. Stream small equal-width groups. No guarantee of 16 GB fit or wall speed follows. Long or fragmented lines need a separately tested resource policy.

Compare primary, marginal coverage, joint upper bound and a local hard partition on identical detected lines. Require exactly matching tightened word boxes before looking at labels. Count every printed word occurrence once, report all 444 identifier occurrences separately, and preserve repeated positions. Missing, clipped, merged, invalid or abstained cases receive zero recovery credit. Count unique spurious intervals and report additional recoverable words per additional crop. The bounded design fails to justify its extra proposals if even the joint upper bound recovers no additional exact words over its primary, or a local partition matches or exceeds recall at equal or lower crop cost. A constructed test varies the internal gap across the two neighboring gaps with ground-truth grouping held fixed, then changes the intended grouping at identical geometry.

Proposal recall is an upper bound for a chooser constrained to these crops. A separate semantic selector would need to choose nonoverlapping owners, resolve roles and handle abstention before normalized reading can earn end-to-end credit. Compare a fitted crop reader with a geometry-augmented whole-line reader on unseen layouts under matched supervision before any deployment claim.

Revised design at [assignment](../../coordination/WP-0132/assignment.md) revision `6d683ed0239c3705e87cf024c0ca2409b54e1335`. The script uses synthetic boxes only. It enumerates every partition of short examples and checks optimality, retention, scaling and witness coverage. Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0132/lattice132.py` with one CPU thread.
