# Which Triton kernel should replace the failed projection grid?

**First test whether the right numbers reached the right outputs. Then test how those numbers were summed.** These questions have different answers even for the same two observed BF16 words. Keep a third path open in parallel, with Triton moving data and the native library doing the multiplication. Defer serial integration until this comparison has a disposition.

The interactive tree delivered with this study lets you follow a failure and enter hypothetical or future measured probe results. The two-page brief summarizes the choices. The coordinator records the review disposition separately. This study reanalyzes the prior run and executes CPU models. None of the new kernels has a device result.

## Four questions, with alternatives at each fork

| Decision | Alternatives | Observation that changes direction |
| --- | --- | --- |
| **1 · What went wrong?** | A substituted operand, wrong destination or stale buffer. A different summation tree. A changed conversion or later propagation. | An exact address test can refute a pure rounding explanation. A disagreement with identical product input isolates the down path. |
| **2 · What should Triton own?** | Transport only, all expert projections, or the one projection type for which a custom implementation survives. | A shape with no surviving custom arithmetic keeps native projection. Copy-only candidates remain eligible. |
| **3 · How should the dot product run?** | Ordered scalar folds, adjacent or chunked trees, striped lanes with two merge orders, a more accurate sum or certified selective correction. | Match sparse witness words at each exact shape. Any missed word rejects that model under the stated assumptions. Agreement earns a harder test. |
| **4 · Where can scheduling help?** | One program group per slot, one owner per common expert tile, or retaining immutable weights across same-width calls to the same layer within a window. | Fixed work per slot is the disjoint control. Compare reuse with the same arithmetic and match changing routes. Repetition can overstate reuse. |

These are intersecting axes. One can combine a proven reduction tree with a new tile schedule. A transport-only kernel keeps a native dot product and provides an independent competitor even if every custom dot product fails. A model of how an error arises is distinct from an implementation claiming to fix it.

## What the recorded failure tells us now

At the [frozen baseline](../WP-0105/findings.md), the device gather schedule matched all seven stages on 3,469 real rows at zero-based layer 1. It beat native dispatch on the six real-input **segment** measurements. The custom [Triton grid](../WP-0105/slot.py) failed even on the first forced singleton. Its timing was withheld. The [old protocol](../../coordination/WP-0105/plan.md), especially its equations and stage boundaries, remains the contract. No new timing or whole-decoder claim follows.

For a row with BF16 input $x$, expert index $e$ in one of six ordered slots, and gate, up and down projection matrices $G_e,U_e,D_e$, the target values are

$$
g=L(G_e,x),\quad u=L(U_e,x),\quad h=b(\operatorname{SiLU}(g)),\quad p=b(h\odot u),\quad d=L(D_e,p).
$$

Here $L$ is that installation's width-one native linear operation returning BF16, and $b$ denotes BF16 storage. $G,U$ have 896 outputs and 1,280 inputs. $D$ has 1,280 outputs and 896 inputs. Keep the sixth and seventh stages unchanged, including the original ordered FP32 weighting and reduction, cast to BF16, and addition of the shared expert. The name *gate projection* here means $G_e$, inside an already selected expert. It excludes the separate 64-way route decision.

The [reader](check.py) counts each natural round in [trial 6](../WP-0105/evidence/trial-6.json) once, including discarded guesses. A round contains one or two physical rows. The 16 forced cases and split replays are outside this table. Counts are rounds with at least one differing word.

| First observed change | Short | Dense | Total |
| --- | ---: | ---: | ---: |
| Gate or up, possibly both | 127 | 1,534 | 1,661 |
| Down after all four earlier stages match | 31 | 259 | 290 |
| No difference at any stage | 15 | 104 | 119 |
| **All real rounds** | **173** | **1,897** | **2,070** |

**Repairing only the input projections cannot explain away the 290 down-first failures.** Only 16 of these 290 showed a difference at the final stage. An endpoint-only check would conceal 274. The [systems author](reduction.md) required all four earlier tensors to agree. The [independent fixture author](isolation.md) asked a broader question. Among 471 rounds with identical product $p$, 331 still had a different $d$, including 145 singletons and 623 changed down coordinates in total. The extra 41 had earlier discrepancies which vanished at the product. The two counts overlap. Content equality at $p$ rules out propagation of different stored product values as the sole cause in those 331 rounds. It does not certify addressing, alignment, hidden state or arithmetic.

### Fork 1 · Are the operands right?

The first difference was `0xbd31` versus `0xbd30` at slot 2, output 71 of the forced singleton. A [constructive counterexample](isolation.md) gets these exact words two ways. Reorder terms to lose a small addend, or keep the order and read a neighboring zero. The original markers were constant along output coordinates and had zeros in most input columns. A substitution could pass them.

Run two orthogonal controls **before** tuning tiles.

1. **Address.** Use four base-128 digits of the logical weight address, one pass each, with a single active input coordinate and exact row scales. Start with columns 128 and 129, outputs 70 and 71, and expert 4, then both sides of tile boundaries, changing routes, invalid inputs and a valid replay after rejection. Require exact integer words from the reference and candidate. The [digit derivation, dense signed control and substitution limits](isolation.md) apply. Inspect both index streams separately if this fails. A shared permutation can leave a dot unchanged.
2. **Propagation.** Supply the same captured product to both down implementations. Then cross native and grid products with both implementations. If $D_0(P_0)\ne D_1(P_0)$, changing down alone matters. If $D_0(P_0)\ne D_0(P_1)$, upstream differences propagate. Both can happen. The earlier archive contains only the diagonal comparisons, stage counts and digests. It cannot reconstruct missing operands. Future isolated fixtures must retain or regenerate the needed tensors under a separate release.

If an address control fails, correct that path and repeat before attributing anything to order. If controls pass, compare the projection results before and after conversion where observable. Different sums on verified operands justify the arithmetic panel. Equal pre-store sums with different stored words turn attention to conversion and output indexing. If the library only exposes its final word, the internal order stays an inference.

### Fork 2 · Which arithmetic model survives?

The failed kernel has 16 output lanes per program tile and 128 positions along the input dimension. Its source accumulates corresponding positions from successive tiles before `tl.sum`. [Triton's sum contract](https://triton-lang.org/main/python-api/generated/triton.language.sum.html) specifies the reduction axis and dtype behavior without fixing a particular binary tree. [Providing a custom combiner](https://triton-lang.org/main/python-api/generated/triton.language.reduce.html) also leaves the pairing schedule open. An explicit tree needs evidence from emitted operations and witnesses. Merely switching to [a block dot product](https://triton-lang.org/main/python-api/generated/triton.language.dot.html) does not impose the native singleton order.

Assume exact finite products, FP32 additions rounded to nearest with ties to even, no range exceptions, and one final nearest-even BF16 conversion. For the synthetic terms below the products and all model inputs are exact. These are hypotheses about deployed arithmetic. With $K$ input terms, define a fold by $a_0=+0$ and $a_{j+1}=\operatorname{RN}_{32}(a_j+t_j)$. For an adjacent tree, pad with zeros to a power of two, pair neighbors, round each addition and repeat. A striped tree first folds columns sharing a residue modulo its lane count. The [systems memo](reduction.md) specifies the alternative half-to-half merge, layout, cost and compiler checks.

| Model | What it computes | Midpoint probes 1–5 | Cancellation 6–8 | Checks 9–12 |
| --- | --- | --- | --- | --- |
| L | Forward fold | 00010 | 110 | 0010 |
| Rev | Reverse fold | 11101 | 001 | 1101 |
| Tree | Adjacent balanced tree | 11111 | 101 | 0101 |
| C16 | Adjacent tree within 16, fold group totals | 11110 | 100 | 0110 |
| C32 | Same for 32 | 11111 | 100 | 0111 |
| S16 | 16 stripes, adjacent merge | 10010 | 010 | 0000 |
| S32 | 32 stripes, adjacent merge | 10010 | 011 | 0100 |
| Far32 | 32 stripes, lower half plus upper half recursively | 00000 | 011 | 0000 |
| S64 | 64 stripes, adjacent merge | 11011 | 000 | 0101 |
| S128 | 128 stripes, adjacent merge | 11011 | 001 | 0111 |
| Exact | Exact mathematical sum rounded once to BF16 | 11111 | 111 | 1111 |

These are **CPU predictions** at both $K=896$ and $K=1280$. L, S32, S128, Far32, C16 and C32 are the six proposals from /002. The chair added the other models and the cancellation tests. Rev and Exact serve as controls as well as candidate behaviors. No signature is assigned to the native library or old grid.

**Construct each panel with one all-ones input and twelve sparse output rows, in a full-size matrix.** All indices below are zero-based input columns. Probe labels start at 1. Reserve distinct output coordinates, for example 71 through 82. All unlisted weights are zero. Capture actual 16-bit words, including the sign of zero.

- **1–5.** Set $a=-11/256$, $b=-2^{-13}$, $t=-3\cdot2^{-31}$. Place $(a,b,t,t)$ at $(0,1,h,h+1)$ for $h=2,32,128$ respectively. Probe 4 puts $(t,t,a,b)$ at 0 through 3. Probe 5 puts $(a,b,t,t)$ at $(0,1,47,48)$. Encode `0xbd30` as 0 and `0xbd31` as 1. Their midpoint $-353/8192$ absorbs one $t$ at a time but moves when two are combined. See [the worked rounding argument](reduction.md).
- **6–12.** Put $(2^{26},1,-2^{26})$ at the following triples in order. Encode positive zero as 0 and positive one as 1. Near either large term, adding one rounds away. Cancelling the large terms first preserves one. This is independent of whether a near-tie example happens to trigger the earlier failure.

| Probe | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Columns | 0,128,1 | 0,33,32 | 95,15,127 | 1,0,2 | 16,0,17 | 63,255,128 | 32,0,48 |

For probe 6, L cancels columns 0 and 1 before encountering column 128, giving 1. S128 loses the unit in lane zero, then cancels the other lane, giving 0. **Five probes suffice within this twelve-probe menu.** The reader exhausts all 495 four-probe subsets. None separates all eleven models. Eighteen five-probe subsets do, including 1, 5, 6, 8 and 9. Use all twelve where possible. The minimum pairwise Hamming distance is two, so a single changed digit cannot yield another listed signature. This detects that error and cannot generally correct it. Any other word, unstable repeat or absent signature leaves the model unresolved. An unlisted algorithm could match all twelve. Repeat with shifted coordinates and unseen inputs before the full seven-stage audit.

### Fork 3 · If the arithmetic differs, what can still be custom?

**A · Preserve the original dots.** In [the transport designs](transport.md), first change only the copy to a packed Triton tile. Then remove the 420 MiB duplicate bank using eight groups of eight known tensors per projection. The group containing the chosen expert alone writes that slot. This trades storage for 24 fixed launches over the three projections. Validate the original signed ID before using the result, bound every address, retain all tensors and inspect code generation for extra loads. [Masked loads](https://triton-lang.org/main/python-api/generated/triton.language.load.html) need an explicit fill value where masked data could enter arithmetic. Do not assume a zero. Compare integer payload words, native width, alignment, scratch and device reservations with the successful gather.

**B · Specialize by projection.** Test the two shapes separately. For example, keep $G,U$ as the existing gather calculations and feed their exact product to a custom down kernel. Or keep down native and try only one of $G,U$. Hold inputs, layouts and the other two projections fixed. Three binary choices give eight combinations including the all-gather control. Eliminate a failed single replacement before combining survivors. Even if all three pass in isolation, test the joint graph for changed strides, buffer reuse, different ordering and invalid replay recovery. A whole-stage replacement for one projection independently avoids up to one third of the gather staging payload. It does not automatically avoid a third of the bank allocation or latency. A complete custom design is still the goal of the arithmetic branch.

**C · Try an accurate sum with a proof of agreement.** [Fable /004](../../agent-reports/eld-fixture-fable/WP-0106/004_2026-12-28_research_eld-fixture-fable.md) shows why more accurate arithmetic alone is insufficient. Take the exact products $(1,2^{-24},2^{-8},2^{-24})$. A left fold and an adjacent tree both reach the BF16 midpoint $1+2^{-8}$ after FP32 rounding. The exact result is $2^{-23}$ higher. Final BF16 words are `0x3f80` and `0x3f81` respectively. The [reader](check.py) also checks a 1,280-term witness with $1,2^{-8}$ followed by 1,278 copies of $2^{-24}$. This proves a possible conflict, without identifying which order the installed native code takes.

A candidate could choose a certified word or abstain. Suppose all products $t_i$ are exact in FP32, each addition uses nearest-even with no overflow, underflow or exceptional behavior, and the longest possible path has $h$ additions. Define $S=\sum_i t_i$, $A=\sum_i|t_i|$, $u=2^{-24}$, and $\gamma_h=hu/(1-hu)$ for $hu<1$. Expanding the rounded tree multiplies each term by at most $h$ factors of the form $1+\delta$, with $|\delta|\le u$. The absolute deviation of that factor product from one is bounded by $(1+u)^h-1\le\gamma_h$ by the binomial expansion and geometric series. The triangle inequality then bounds sum error by $\gamma_h A$. When no smaller depth is proven, $K-1$ bounds any binary tree of the $K$ inputs.

Only certify when an outward-rounded enclosure covering the whole interval $[S-\gamma_h A,S+\gamma_h A]$ is inside one BF16 rounding cell, including any uncertainty in computing the enclosure. Use a conservative rejection on boundaries, zero-sign ambiguity, nonfinite or subnormal cases and any unproved arithmetic premise. Check the proposed output is that word. The bound is sufficient and can be loose. Exact sums and bounds cost time. A projection fallback must preserve full native shape and layout. Slicing one coordinate can change the reference. A fixed replay that always runs both paths receives no saving from abstentions.

**Correction to /004.** The chair challenged the leap from individual errors to nearly certain projection fallback. The author [withdrew that ranking in /008](../../agent-reports/eld-fixture-fable/WP-0106/008_2026-12-28_research_eld-fixture-fable.md). For per-coordinate rejection probabilities $q_i$, the union contains each event and has probability at most their sum, so $\max q_i\le p\le\min(1,\sum q_i)$. If every coordinate has the same rejection event of probability 0.02, the whole projection falls back with probability 0.02. Independence gives $1-0.98^{896}$ instead. Neither dependence model is measured. We do not adopt the uniform-phase probability estimates, an unqualified FP32 contract, or a whole-network integer premise. In particular the old marker's down input includes a rounded activation. Its magnitude and integrality need separate checks. The saved dense gate counts tighten the estimate of changed projections in /008 to between 1,041 affected rounds and 1,552 differing words as lower and upper bounds on the number of affected slot projections. This does not estimate certificate failures.

There is a stronger limit on **whole-round retries of the unchanged failed grid**. Treat gather time $G$ as constant within a width, combined grid and decision cost $C$ as additional per round, and assume additive, genuinely skipped work. A perfect checker must reject at least the observed mismatch fraction $f$ to satisfy all seven stages. Winning requires $C+pG<G$, hence $C/G<1-p\le1-f$. The archived grid failed 581 of 671 singleton rounds and 1,370 of 1,399 pairs. Even with perfect identification, the allowed shares are strictly less than $90/671$ and $29/1399$ respectively (about **13.41%** and **2.07%**). With varying costs use the sum of gather costs on saved rounds as the ceiling on extra work. These are break-even conditions for this replay, never a measured grid cost, a bound on improved arithmetic, or a reason to reject finer-grained correction.

### Fork 4 · How should work be assigned?

The chair proposes a **matched-tile schedule** alongside slot dispatch and the [transport author's retention design](transport.md). Row $r$ has distinct expert IDs $e_{rj}$ at slots $j=0,\ldots,5$. At $R=2$ retain twelve fixed program groups. Compute a six-by-six equality table on device. Row zero owns its normal output tile and, if there is a match, a second independent accumulator for the other row's tile of the same expert. A matched row-one group exits without writing. Every unmatched group writes its own tile. Keep all slot positions, both inputs and the validated arithmetic order per accumulator. Invalid routes can break uniqueness, so substitute safe distinct IDs per row for the entire invalid record before dispatch, reject it at the fence and clear mutable tags.

Each row-zero slot has at most one partner and each row-one slot either has one owner in row zero or owns itself. This partitions the twelve outputs even under reversed order. For two shared experts, ten owners perform twelve independent projections. On identical expert lists with different inputs, copying the first output to both rows is wrong. No claim of equal arithmetic follows from unique ownership. A second accumulator can change the emitted tree. Use the very same arithmetic in the independent-slot control, including a six-slot singleton and the split pair.

**Three different reuse opportunities**

- **Across simultaneous rows.** If $m$ experts are shared, the ideal logical read count falls from twelve complete sets to $12-m$. Layer 1 had 540 common selections across 1,399 pairs. Its ideal redundant fraction is $540/(12\cdot1399)=3.22\%$. Of those pairs, 973 were disjoint. Across all eleven layers the fraction was 5.38%. Use the layer 1 number to plan layer 1. A cache can reduce exposed savings to zero. At fixed arithmetic, let one matched set save $c$ microseconds of exposed work and table construction plus occupancy effects cost $a$ microseconds per pair. Positive net saving requires $540c>1399a$. At hypothetical $c=10$, $a=3$ wins by 1,203 µs and $a=5$ loses by 1,595 µs across those pairs.
- **Across successive calls.** A private retained-weight map can move logical slots without copying immutable weights. In layer 1, same-width, same-row replay across consecutive calls of that width found 240 of 4,026 singleton visits and 2,257 of 16,788 paired visits reusable after permutation, compared with 100 and 765 in fixed slots. This is the predictive trace, including discards. Ordinary serial reuse remains unknown. At a cost of 39.375 MiB for six persistent sets and 78.75 MiB for twelve, compare misses plus inverse permutation against unconditional direct copies. A hit never licenses reusing an output.
- **Across projection stages.** Gate and up consume the same input. They can share one dispatch and input load only if each projection retains its verified accumulation, intermediate BF16 storage, activation and multiplication boundaries. Compare separate versus joint launches at fixed schedule. Under an idealized one-read model with full projections, a singleton saves at most the duplicate six logical 1,280-element BF16 input vector reads (15 KiB) against 39.375 MiB of three-projection weight payload. This is a launch hypothesis. Real tile rereads and register pressure remain unknown.

These three savings cannot simply be added. For example, if a retained-weight hit already removes a transfer, a shared tile cannot eliminate that same transfer again. First compare each mechanism independently, then compare the combination with both parents.

## Decision and stop rules

1. **Run the address controls and the packed arithmetic panel at both widths** under a separately reviewed future device release. Test the native singleton, frozen grid and explicit rivals using the same layout. Include positive and negative single terms, reversed slots, stale-buffer challenges and changed inputs. Keep exact stage checks including signs of zero. Stop arithmetic attribution on a failed address control. A new order matching only one shape is a specialized candidate.
2. **Keep the packed-copy and direct-copy hybrids in the same comparison.** If no modeled order matches, retain the native projections, record the unmatched signature and redesign the arithmetic probes instead of choosing the nearest signature. Inspect generated instructions, actual addresses where defensible, setup and lifetime under a fixed bank. A new numerical contract requires a separate decision.
3. **Before timing**, repeat the [seven-stage gate](../../coordination/WP-0105/plan.md) on the full two-window population for every implementation. Include held-out constructed shifts, real nonzero-overlap pairs and all invalid controls. One changed bit rejects that variant. Keep control failures and missing observations explicit. Compare eligible variants with gather and their immediate simpler parent on the same changing sequences, split by width and window. Include setup, synchronization, misses, preserved outputs, graph teardown and peak memory separately from warmed segment time. Rotate and reverse order for eight matched blocks, each covering the same sequence. A positive decision requires all eight wins and median paired saving above the larger within-arm range. Otherwise report unresolved or a symmetric loss. Include a repeated-input control to expose optimistic caching results. No production, serial integration or timing release is implied.

### Reproduce the offline study

[Assignment](../../coordination/WP-0106/assignment.md) · [Previous evidence](../WP-0105/evidence) · [Original protocol](../../coordination/WP-0105/plan.md). Parent `42fab53b5948114a5dab4c5e1129ee532471e655`. The code verifies the pinned source records and recomputes the stage partitions, weights, schedule ownership, example words, arithmetic signatures and separating subsets. The adjacent handoffs are integral to this design. Hardware accumulator order, exact cause, memory traffic and custom latency remain open.

```sh
python3 -I -B docs/research/WP-0105/crosscheck.py
python3 -I -B docs/research/WP-0106/check.py
```
