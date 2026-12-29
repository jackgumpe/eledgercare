# Which architecture could move Linux OCR beyond Eleven?

**Which operations could two windows share at a meaningful scale, and could a different reader detect uncertainty before committing a line?** The first question concerns exact execution. The second could start with verified drafts or require a separate quality target. The runtime challenge below changed my initial preference. We leave performance, difficulty and implementation choices open.

[Eleven](../WP-0111/findings.md) averaged 231.715 seconds for 48 pages on one preloaded RTX 5070 Ti. Expert graphs cut 19.50% off the previous engine, but duplicate banks cost 4,620 MiB. Peak reservation left 464 MiB under the study cap. One three-page window accounted for 47.1% of output tokens. We have no post-change decomposition showing how much of the remaining wall time is CPU issue, GPU work, or synchronization. That uncertainty motivates competing explanations.

## The branching discussion

| Question | Familiar approach | Proposed variation | What could defeat it |
| --- | --- | --- | --- |
| Can two contexts fit? | One packed weight owner with native views | Match expert positions to independently mappable backing pages | No eligible backing or no net physical savings |
| Can the CPU work while the GPU runs? | Return the original IDs on a copy stream | Start only the prefix of shared work justified by rejection cost | Waiting moves to the join or transfer costs more |
| What deserves the second row? | Pair independent requests | Let a verified guess compete with a real row at a predicted imbalance | The guess displaces useful work, even when correct |
| Can two rows share weights? | Run in lockstep | Bound the benefit of any ordered pairing with hindsight | Too few paired steps or little saving per shared call |
| How can identical line items stay distinct? | Parallel regional text proposals | Assign ownership of ink cells before reconciling proposals | Rules connect rows or split a wrapped line |
| Can a page reader challenge its own output? | Scan the grid in a few directions | Bound every admissible path's class margin in one recurrence | Unmodeled paths, a wrong shared label or excessive abstention |

The linked author memos are part of this handoff. They supply the full definitions, costs and worked checks for their branches. The discussion below records changes in the authors' positions and the chair's additional constructions. “Creative” here means a testable variation proposed in the session. We make no claim to have established publication priority.

## Does a guess deserve to displace a real row?

The [discovery author](decoding.md) started with independently prefilling two adjacent three-page windows. At a routed layer, pair only the expert calls that are ready. Preserve separate attention histories, state, masks, order and callbacks. [Eleven's width-two shadow](../../coordination/WP-0111/plan.md) checks the expert operation on recorded pairs. It gives no guarantee that a pair of complete contexts fits or that either full stream remains exact.

If the two windows need $A$ and $B$ serial decisions, greedy real pairing needs $\max(A,B)$ rounds. Each pair advances both by one until one stops. With $m$ attempted predictions in the first window and $h$ hits consuming one extra decision each, the toy count becomes $m+\max(A-m-h,B)$, for feasible attempts. This assumes equal round times and zero overhead. At $(8,3)$, two perfect predictions cut eight rounds to six. At $(5,5)$ they turn five rounds into seven. The prediction can be right and the schedule wrong.

**The first trigger produced no benefit.** We replayed one concrete reading of /003 against the existing [stock output IDs](../WP-0086/evidence/document-0.json). Pair adjacent windows in register order. Treat the initial page marker as prefill. At the first point when one active prefix has crossed two page boundaries and its partner none, offer the latter a single burst of up to two attempts. Use only unanimous followers of its longest repeated suffix of length 2–8 in the last 1,024 committed IDs. Stop the burst on abstention, miss, page change or stop. No advance knowledge of the window lengths enters this choice. The only eligible pair was w01 with w02. At prefix length 170 the long window's longest match had length four and three different followers. The policy abstained.

On those 16 windows the resulting count was 1,716 real pairs plus 2,673 singletons, **4,389 rounds either way**. This is bookkeeping on saved tokens. No measured seconds follow. The discovery author withdrew the trigger without tuning it. Preserve real pairs while both streams are ready. Consider verification on the remaining tail as a separate hypothesis. The [earlier predictor](../WP-0103/findings.md) lost all eight serial comparisons on an earlier engine. The earlier [speculative decoding paper](https://arxiv.org/abs/2211.17192) concerns distribution preservation. Here a survivor must also match the exact guarded token, cache, stop, correction and callback history.

With constant singleton cost $s$ and paired cost $p$ in seconds, the gross saving on this schedule would be $1716(2s-p)$. All extra setup, queuing, contention, retained output and fallback must cost less in total. A second context may simply exceed the cap. Per-window latency can get worse even where document throughput improves.

### Runtime challenge and revision

[Opus /005](../../agent-reports/eld-owner-probe/WP-0112/005_2026-12-29_review_eld-owner-probe.md) challenged my initial preference for real pairs. I had priced opportunities without checking the scale of the shared operation. I withdraw that performance preference. There are two separate questions.

**How much of the tail is a scheduling choice?** Opus proposed a two-slot queue. Admit windows in register order to the next free slot, resolve ties by slot number and buffer outputs for publication in original order. With zero prefill or dispatch delay and one decision per busy slot per round, maintain two finish rounds initially zero. Add the next window's decision count to the smaller finish round. This is exactly its completion time because it begins as soon as that slot is available. Induction gives the makespan as the larger final sum. The rule needs no future lengths at dispatch. The totals and an independent round-by-round simulation both gave 2,974 paired rounds and 157 singletons, **3,131 rounds**. The two-slot capacity floor is $\lceil6105/2\rceil=3053$. A boundary case uses three windows of lengths 1, 1 and 10. The last starts with no useful companion, so refill needs eleven rounds, well above the floor of six. A shared prefill path or waiting for in-order publication can also erase the apparent advantage. Most of the earlier 2,673 singletons are avoidable in this toy model. Do not design a speculative decoder around that number.

**How much work could actually be shared?** In the proposal, only the routed expert replay would share a submission. Attention, router state, other layers and decisions stay separate. [WP-0110](../WP-0110/findings.md) recorded [layer-one medians](../../coordination/WP-0110/summary.json) of 278.620 µs split and 199.260 µs together on dense predictive pairs. Their difference is 79.360 µs. If every paired call across all eleven layers saved that exact difference, with no other changes, the scales would be $1716\cdot11\cdot79.360$ µs or **1.498 s** for fixed pairs and **2.596 s** for refill. The first is smaller than Eleven's 1.596 s two-pass spread. That spread is descriptive. Neither calculation is a prediction, a bound or a statistical decision. Even eleven times the 127.044 µs isolated dense singleton median is just 1.397 ms beside 36.6 ms per decision for the dense window. These clocks cover different work. Subtraction would not identify a 35 ms wait. Earlier [WP-0105](../WP-0105/findings.md) resolved no advantage over split calls on four natural disjoint pairs using the older gather design.

The existing [expert hook](../WP-0111/banks111.py) binds one window for generation. The [attention router](../WP-0091/replay.py) also checks ordered calls on a single binding. All 1,413 qualification pairs in the earlier expert study coupled tokens within a context. Neither a second live window nor arbitrary interleaving has been demonstrated. A much larger opportunity would need to encompass more of the step, for example attention and other projections with separate histories. That is an untested alternative with stronger exactness obligations. After the longer checkpoint, first establish where time is actually spent before choosing engineering work.

### How much expert work could two streams share?

The chair tested whether overlap alone could justify pairing. We used the w09 and w02 **qualification histories**, not traces from the whole-document clocks. Retain the first row of every predictive round, and its second only on a hit. The two resulting sequences have 210 and 2,878 decisions. The [verdict convention](../WP-0103/judgment.py) counts stop in place of the first emitted ID. The two windows are deliberately different lengths and are not neighbors in the adjacent-pair calculation above.

For each retained step let $E_i$ and $F_j$ contain its 66 ordered-layer identities $(\ell,e)$, six different expert IDs within each of eleven layers. Count one possible second use of an expert's weights per intersection. Do not share its result. An admissible match advances each stream in order, with at most one mate per token and the same mate in every layer. Define $M(i,j)$ as the largest number of such second uses over prefixes of lengths $i,j$. Give empty prefixes zero. For one-based step indices,

$$
M(i,j)=\max\{M(i-1,j),\ M(i,j-1),\ M(i-1,j-1)+|E_i\cap F_j|\}.
$$

The last steps either meet, or at least one is unpaired, since two crossing matches would reverse order. Removing that choice leaves the corresponding prefix problem. Appending it to an optimal prefix attains each term. This proves the recurrence by induction. For sequences of single experts $(a,b)$ and $(b,a)$, two independent best matches would cross. Only one is attainable. The [checker](check.py) compared the recurrence with exhaustive enumeration on 1,600 tiny sequence pairs.

| Alignment of the two saved histories | Potential second uses | Fraction of 203,808 original expert uses |
| --- | ---: | ---: |
| Pair from the start until w09 ends | 3,421 | 1.6785% |
| Best possible ordered schedule given both complete histories | 10,543 | 5.1730% |
| Each short step chooses independently, even reusing the same partner | 10,996 | 5.3953% |

The last row relaxes order and exclusivity. The middle row is an offline ceiling for this restricted reuse policy. Actual routes of future steps are unavailable at dispatch. Even repeated weights could already be cached. **None of the percentages bounds the time saving from sharing submissions**, different memory traffic, another pairing population or more than two streams. A later matched disjoint-route comparison could test dispatch with zero common weights.

**Why both denominators matter.** [Neon /006](../../agent-reports/eld-math-reviewer/WP-0112/006_2026-12-29_review_eld-math-reviewer.md) challenged the inference that expert overlap itself is rare. The short window offers only $210\cdot66=13{,}860$ slots. Even identical routes could share at most $13{,}860/203{,}808=6.80\%$ of all uses. Of the short side's slots, $3421/13860=24.68\%$ match in lockstep and $10543/13860=76.07\%$ under ordered hindsight. Neither is a measured cache hit rate. The large imbalance argues for measuring overlap on balanced windows and recording the proportion actually paired. Low whole-history reuse alone cannot reject a shared-weight design.

[Opus /008](../../agent-reports/eld-owner-probe/WP-0112/008_2026-12-29_review_eld-owner-probe.md) accepted the runtime revision for discussion. The three-window example above shows an unreachable capacity floor. Refill and fixed pairs tie in that example. Changing from split calls on the same two inputs to two singleton medians from different rounds also changes the hypothetical gap to 54.828 µs. This is another reason to leave the ranking open.

## How the storage and scheduling proposals interact

**Storage.** The [storage author](storage.md) gives a constructive permutation over 64 expert positions and a proof for whole interior pages. The familiar option makes the packed layout the sole original owner on a fresh load. If that cannot be done, the alternative keeps the native addresses stable. At hypothetical 128 KiB granularity, separate gate, up and down maps can leave only 132 MiB of new backing against 880 MiB for a common permutation in the worked example. At 2 MiB, even the theoretical best leaves at least 4,092 MiB. These figures describe specific hypothetical layouts.

The chair checked the [CUDA 13.0 driver API for cuMemMap](https://docs.nvidia.com/cuda/archive/13.0.0/cuda-driver-api/group__CUDA__VA.html). It requires a zero source offset. Aligned interior addresses alone therefore earn no credit. After discussion the author would set the alias design aside unless independently mappable handles at offset zero are demonstrated. One packed owner with native views is the stronger fresh-load candidate. Account for checkpoint loading, parameter lifetime, prefill, backing, and peak physical bytes even if an allocation sits outside the PyTorch accounting. Saving memory could enable a second live context. That does not itself save decode time.

**Overlap.** [Current replay](../WP-0105/challenge105.py#L83-L113) reads one validity scalar behind the routed calculation. The [systems author](overlap.md) would check a copy of the six original signed IDs per row on the CPU and advance some private shared-expert work before learning the verdict. Under the fixed-service model in /002, choose the earliest prefix achieving the fastest valid join subject to a rejection drain bound. In the constructed example the valid join and invalid drain change from $(22,7)$ to $(19,10)$ ticks. Advancing all three groups still joins at 19 but drains at 19. Higher setup makes one group join at 23. On the real baseline a 1% whole-document improvement from this change alone would need about 34.5 microseconds net per routed call. Timing of those waits is unknown.

**Joint objection.** Systems identified a failure at the intersection. Two windows choosing $[5,3,7,8,9,63]$ are both valid. A single uniqueness mask over both rows would reject them. Replacing the second row's last value by 64 is invalid, but clamping produces the same two GPU inputs. The original 96 bytes need independent masks, immutable ownership through copy completion and a link to both request generations. Withhold both callbacks on rejection, drain all private work and charge the healthy stream's delay. An immediate valid retry on a clean test fixture must recover both original states. A CPU predicate alone does not establish stream safety.

## Two identical oil filters, or the same line read twice?

[Fable's memo](../../agent-reports/eld-fixture-fable/WP-0112/004_2026-12-29_research_eld-fixture-fable.md) gives the two pages the same proposed texts. Page A really has two copies of “OIL FILTER 1 12.50”. Page B has one line read twice. A function of the proposed text multiset has identical input and must fail on at least one. This defeats a whole class of deduplication rules. Other sources of identity are possible. We narrow the memo's opening necessity claim to a **sufficient condition** for this particular solution.

Start with parallel proposals, as in the wider [text spotting literature](https://arxiv.org/abs/2211.10772). Connect neighboring ink patches in a graph. Require exactly one owner of every ink patch, the same owner at both ends of each edge, and a connected nonempty support for every proposal. Owners are constant along paths. Connectedness then forces exactly one proposal per component. This gives one proposal per real line **if** components coincide with real lines. A ruling can join two legitimate rows, making a merged answer pass. A wrapped line can split. The tests alone cannot establish separability, correct content or reading order. One known counterexample would defeat a guarantee for that layout.

A proposal can remain a draft if the target verifies every committed decision and restores its complete state after rejection, including edits, position, caches and stop behavior. Such a target would also preserve its own OCR errors. A standalone reader needs held-out line identities, text, order, occurrence recall, false acceptance, abstention and coverage. Match occurrences one to one before counting omissions and spurious occurrences. Annotate splits and merges without charging an error twice. For $N$ complete documents use mean seconds $\sum_{i=1}^N(P_i+V_i+F_i)/N$ if serial phases do not overlap. Charge proposal, verification and actually executed fallback seconds once, even after abstention. A fallback fraction must multiply the conditional mean fallback time. Use elapsed time for overlapping phases. Retain failed documents and disqualify inaccurate exact runs. The small first question is whether the known row identities survive the practical grid and gap rule.

## Can two scans agree and both miss a third answer?

The chair's proposal adapts Jack's discussion draft on liquid time constants. It asks whether **every allowed way through the image would vote for the same class**. The answer could be useful for deciding which region or digit to propose. It cannot remove the dependence on previous generated tokens. This is a restricted new page reader, requiring its own parameters and quality evaluation. It is separate from the equations used by the research baseline.

**Starting point.** [Liquid time constants](https://arxiv.org/abs/2006.04439) give continuous dynamics. [VMamba](https://arxiv.org/abs/2401.10166) scans multiple directions. [DAG-RNN](https://arxiv.org/abs/1509.00552) propagates image context on directed acyclic graphs. [Interval bound propagation](https://arxiv.org/abs/1810.12715) bounds sets of possible activations. Our question here concerns the exact worst pairwise class margin over a particular family of paths. It differs from checking a few scan orders or taking independent coordinate bounds.

Use a grid of $H$ rows by $W$ columns of patches. Fix a source 0, state $h_0\in\mathbb R^d$, and a set of allowed right and down edges based on pixels. Use only reachable cells. For an edge $e=(u,v)$ let $A_e\in\mathbb R^d$ be an input-derived target, $\lambda\ge0$ the leak rate, $f_e>0$ a scalar gate rate fixed from the image and $\Delta>0$ the step duration. Rates are per unit time. Hold the inputs fixed over the step. Subtracting the equilibrium $f_e A_e/(\lambda+f_e)$ from the differential equation gives exponential decay at rate $\lambda+f_e$. Hence

$$
\dot h=-(\lambda+f_e)h+f_e A_e,\qquad
h_v=a_e h_u+b_e,\qquad
a_e=\exp[-(\lambda+f_e)\Delta],\qquad
b_e=(1-a_e)\frac{f_e}{\lambda+f_e}A_e.
$$

**Move the test ahead of path enumeration.** Suppose class $k$ has score $w_k^\top h+\beta_k$ with $w_k\in\mathbb R^d$ and scalar bias. Choose a candidate $c$ from a reference path. For each rival $r$ among the other $K-1$ classes, fix $w=w_c-w_r$. Propagate a single number per cell for that comparison.

$$
L_0=w^\top h_0,\qquad
L_v=\min_{e=(u,v)}(a_e L_u+w^\top b_e),\qquad
\text{require}\quad L_v+\beta_c-\beta_r>0.
$$

Every path reaching $v$ finishes with one incoming edge. On that edge a nonnegative scalar preserves the order of the projected scores. The minimum over paths to $u$ therefore gives an attainable minimum for that edge. Taking the minimum over edges proves the rule by induction. Bias enters once at the destination. Positivity against every rival proves unique agreement on every permitted path in real arithmetic. A tie abstains. With $E$ edges the arithmetic work is $O(E d (K-1))$ for one fixed candidate across the grid, with $O(H+W)$ successive grid diagonals and additional work within each diagonal. Different candidates can require additional passes.

**A missed route.** Number a two by three grid in row order $0,1,2$ over $3,4,5$. Use scalar $h_0=0$, $a_e=1/2$, $w=1$ and zero bias. Set all offsets to zero except $b_{2,5}=1$, $b_{3,4}=2$, $b_{1,4}=t$. These are attainable with $\lambda=0$, $f_e\Delta=\log 2$ and $A_e=2b_e$. The right-right-down, right-down-right and down-right-right margins are $1,t/2,1$. At $t=-2$ the two outer paths agree while the middle path votes against them. At zero it ties. At two all three agree. We checked the recurrence against enumeration on 8,748 scalar rational cases with uniform decay within each graph. After /006 highlighted the limited coverage, [512 supplemental examples](../../coordination/WP-0112/coverage.py) varied the seven edge scalars independently with two features and four projection directions. They also reproduced the unequal-feature counterexample below. These examples exercise the stated argument, with no claim for stacked nonlinear layers.

**Why project first?** If the only states are $(0,0)$ and $(1,1)$ and $w=(1,-1)$, a bias difference of $1/2$ gives both margin $1/2$. Independent coordinate intervals also admit the unreachable corner $(0,1)$, which gives $-1/2$. Projection retains that correlation. Conversely a separate decay per feature breaks the argument. Both original states project to zero, but multiplying the coordinates by $1/4$ and $3/4$ respectively sends the second projection to $-1/2$. Feedback from the hidden state also breaks the fixed-edge premise. Numerical use requires conservative error bounds. A plausible route excluded from the graph or a consistently wrong label defeats any interpretation as a correctness certificate.

Compare a few fixed scans and the all-path rule on the same restricted reader, regions and known labels. Measure wrong accepted regions per accepted region **and** per eligible region, coverage, abstentions and complete elapsed document time including fallback. Report zero accepted regions as undefined conditional risk. A useful rule would filter wrong proposals at comparable coverage and cost. If the extra disagreements reject only correct proposals, or the necessary scalar gate loses too much accuracy, this direction loses its rationale. A parallel reader could combine the two questions. Preserve occurrence identity first, then challenge each proposed label. Neither check repairs the other's blind spot.

## The next observation comes before any new build

A possible checkpoint is **192 synthetic pages in 64 three-page windows**. Keep the existing engine, window size and timed path. Mix ordinary windows with separated clusters of dense pages. Put legitimate repeated items both within and across page boundaries. Preserve known occurrence identities, ordering and stops. Include a comparable ordinary subset. Four times the document length tests sustained processing and cleanup. It does not lengthen the model context. This is an illustrative design for discussion, without a timing prediction, difficulty tier or execution release.

1. Retain complete elapsed times, failures, output identity and order, peak reservation and cleanup using the existing evidence. Compare to the same workload under the designated control before attributing any gain. A crash, growing memory or mismatch takes precedence over optimization ideas.
2. Outside the clocks, count retained decisions per window, paired opportunities and the tail under both fixed adjacent pairing and immediate refill. If both share enough costly work, a disjoint-route control can test the value of dispatch alone. A dominant tail even after refill prompts a different question about verification after the shorter window stops. Neither count establishes that a second context fits.
3. Compare saved multiplicities to known occurrences. Disagreement with the serial model makes quality a distinct question even if a faster engine reproduces every ID. Check cheap geometric counterexamples before considering training.

A later exact experiment would compare each candidate to serial Eleven on the same resident weights, inputs and device, keep the storage layout fixed for scheduling comparisons, and charge setup, transfers, errors, retries, release and fallback. Require exact state and output, bounded memory and a whole-document gain. No proposed direction gets credit merely for fewer rounds.

## Reading and reproduction

The starting closeout is cff46484066dddfdcb51cc731c5ad5b1f88b2308. Author materials through fa08b31611f258bc1e4002567f247d79c05267b6 and the [pinned inputs](../../coordination/WP-0112/offline-inputs.sha256) at 9fa8ae84c5faf063b83a515709c446bb44d182a4 accompany this discussion. Jack's private “Post-attention mechanisms from the liquid time-constant equation”, section 3 equations 11–13 and section 6 equations 42–45, supplied the fixed-gate starting point. SHA-256 f21bbedf04c3720ece6b82220cc2ee24211ea619a7d5b11790d4bdc1154caf3d. The projection test and counterexamples are the chair's proposal. The private file is unnecessary to run the checks.

From the repository root use Python 3.12 without optimization. The [expected output](../../coordination/WP-0112/checks.txt) records the finite results. The examples use no model, GPU or timing measurements.

~~~
sha256sum --check --quiet docs/coordination/WP-0112/offline-inputs.sha256
python3 -I -B docs/research/WP-0112/check.py
python3 -I -B docs/coordination/WP-0112/coverage.py
~~~
