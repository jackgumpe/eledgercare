# Why the projection grid changed words and which transfer won

**The addition order explains every targeted discrepancy we tested.** The device evidence supports a 32-stripe order for native projection and a different 128-stripe order for the grid. Both hybrid copy kernels retained the native arithmetic and passed the seven-stage comparison. Packed copy gave the shortest warmed times. Direct copy beat gather and removed a 420 MiB duplicate bank in separate allocator tests.

## What was compared

Every result concerns the first routed layer of the verified Linux checkpoint on one RTX 5070 Ti. The chair repeated the original warm-up and both reference runs followed by a predictive capture on each of the same two synthetic three-page windows. Predictive guesses include discards. There are 671 singletons and 1,399 pairs across 2,070 natural rounds, or 3,469 physical rows. The additional 16 synthetic route cases are reported separately. None of the experimental outputs entered the generator.

- **Gather** selects six or twelve matrices from a contiguous 64-expert bank with the existing device indexing operation.
- **Packed copy** moves the same words from that bank in three Triton launches. Arithmetic stays native.
- **Direct copy** binds the original expert tensors in eight groups of eight per projection. One group owns each output slot. This takes 24 fixed launches, with no duplicate bank needed.
- **Frozen grid** performs the dot products itself. It serves only as the numerical diagnostic. It remains outside the transport timing comparison.

Gate and up have input width 1,280, down 896. The [protocol](../../coordination/WP-0107/plan.md) specifies the complete projection equations, original-slot order, controls, inference assumptions, decision rules and failure treatment. The [prior study](../WP-0106/README.md) gives the eleven arithmetic models and exact word examples.

## First rule out simple operand and conversion errors

All 45 address checks passed. Both paths matched 412,968,960 expected BF16 words each. They also agreed with a separate integer checksum calculation. That covers every input column and output on three fixed layouts spanning **12 of 64** experts. A shared permutation or a failure triggered by other data could escape. The separate word-copy tests exercised all 64 experts.

The [rotating panel](evidence/trial-7.json) included two repeats and all six slots. Each output received all 22 probes. There was no repeat, output or slot variation within either shape and path. Signed single terms and both positive and negative conversion ties matched nearest-even expectations. Probes 2, 4, 7 and 10 distinguished the two paths at both widths. The third high-column challenge also distinguished them at 896. The five-term synthetic addressing witness returned `0xbd30` on both. It demonstrated ambiguity in the earlier reasoning, and did not reproduce the live disagreement by itself.

| Input width | Native, original 12 | Grid, original 12 | Native, extra 3 | Grid, extra 3 |
| ---: | --- | --- | --- | --- |
| 1,280 | 000000110000 | 010100010100 | 000 | 000 |
| 896 | 000000110000 | 010100010100 | 000 | 001 |

For original probes 1–5 a zero denotes `0xbd30` and a one `0xbd31`. Later digits denote positive zero and one. The native signature matched Far32. The grid matched none of the eleven proposed models.

## How the sum-order test works

Take three distinct input columns with products $+2^{26}$, $-2^{26}$ and $1$. All other products are zero. If the large terms meet first they cancel and one survives. If the unit meets either large term first, it rounds away in FP32. The spacing even on the closer side of $2^{26}$ is four. That is enough to distinguish which pair met first from a single BF16 word. Rotate the unit through the three positions. Exactly one placement should give one. Its position identifies the leaf that joined last.

This observation has a stronger use than comparing signatures. Pick two pivot columns $a,b$. For each other column $x$, if $a,x$ meet first they belong to the same side of the first common ancestor of the pivots. The symmetric case puts $x$ with $b$. If $a,b$ meet first, $x$ is outside their common subtree. Reconstruct the two sides recursively. For the outside problem keep one pivot as the representative of the collapsed subtree, then expand it again. Contraction preserves the first common ancestors with any outside leaf. Induction from the unique trees on one or two leaves proves reconstruction for a fixed unordered binary tree. [Full argument, counterexamples and limits](../../coordination/WP-0107/plan.md).

For example, if three outputs for a triple were $(0,0,1)$ with the unit at $a,b,x$ respectively, the pivot pair cancels before meeting $x$. All-zero or multiple-one patterns are inconsistent with this assumption. A binary fit only specifies a possible order of effective additions. Different hardware implementations can agree on every tested word.

The diagnostic used six slots on one synthetic singleton route. Each triple was presented at two outputs half a matrix apart, preserving the within-tile offset because both half widths are divisible by 16. The separate 22-probe panel rotated through all positions. Pair predictions are extrapolations from this singleton experiment. A fit can fail on untested alignments, values or different code generation.

## Two orders recovered from the GPU

| Input width | Path | Fitting triples | Unseen successes | Longest addition path |
| ---: | --- | ---: | ---: | ---: |
| 1,280 | Native | 14,130 | 4,096 / 4,096 | 44 |
| 1,280 | Grid | 12,056 | 4,096 / 4,096 | 20 |
| 896 | Native | 8,691 | 4,096 / 4,096 | 32 |
| 896 | Grid | 7,896 | 4,096 / 4,096 | 17 |

Here is a compact description checked after the run. Let $t_i$ be the term at input column $i$ in a length-$K$ dot product. Write $a\oplus b$ for addition rounded to FP32, $L$ for an increasing-index left fold using that operation, and $H$ for repeatedly adding corresponding entries of the two halves of a power-of-two vector. For example $H(a,b,c,d)=(a\oplus c)\oplus(b\oplus d)$. Define stripe $s$ of $m$ stripes by $v_s^{(m)}=L(t_s,t_{s+m},\ldots)$ up to $K-1$. Both paths store the final result at BF16.

- **Native.** Use $H$ on the 32 values $v_s^{(32)}$. Its successive merge distances are 16, 8, 4, 2 and 1.
- **Grid.** Form 128 values $v_s^{(128)}$. For $j=0,\ldots,15$, compute $u_j=L(v_{8j}^{(128)},\ldots,v_{8j+7}^{(128)})$. Then use $H$ on the sixteen $u_j$. The fold over eight neighboring values is what the original S128 proposal missed.

For a check by hand, put $+2^{26}$ at column 0, $-2^{26}$ at 32 and $1$ at 33, with zeros elsewhere. Native first cancels inside stripe 0, leaving one. Grid folds stripes 32 and 33 into the same local group and loses the unit, leaving zero. This is measured probe 7. A balanced merge over the 128 stripes can also lose that unit. Multiple probes are needed.

The [structural reader](structure107.py) builds each explicit model and compares the exact sets of leaves below all internal nodes, ignoring sibling orientation. It matched every one of the 1,279 and 895 internal nodes respectively for each proposed description. Native and grid share only the overall root among nontrivial leaf sets at either width. The explicit descriptions reproduced every recorded triplet response and all 1,148,928 rotating-panel words. This is a post-run description of the fitted structures. The 4,096 holdouts per cell were excluded from fitting the trees. The panel also informed the earlier model choices. [Observed answers](evidence/trial-8.json) · [Structural checks](../../coordination/WP-0107/structure.json).

### Does this predict the actual failure?

Before execution the protocol fixed the first differing coordinate in up to 64 differing rounds per window and projection. Down uses the same native product on both paths. On all **384 natural coordinates**, and separately 32 forced coordinates, each tree predicted its own measured BF16 word. This includes expert 4, slot 2, gate output 71 on the first forced singleton. Native returned `0xbd31` and the grid `0xbd30`. The two orders predicted exactly that pair. Weight rows stayed in the local process. The saved observations let a reader compare predicted with measured words but reproducing the predictions on those operands requires the original model and inputs.

The eager grid reproduced the earlier seven-stage digests and discrepancy counts on all 2,086 rounds including forced controls. The grid still failed in 1,951 of 2,070 natural rounds. These selected disagreements support an explanation of observed numerical behavior. They do not estimate general model accuracy, identify machine instructions, or establish that any rewritten Triton kernel will reproduce the native order.

## What the crossed inputs reveal

Let $P_0,P_1$ denote native and grid products, $D_0,D_1$ the respective down projections and $D_{ij}=D_i(P_j)$. Each count below is a natural round with at least one changed word.

| Contrast | Short | Dense | Total |
| --- | ---: | ---: | ---: |
| Down path alone on the native product, $D_{00}\ne D_{10}$ | 121 | 1,395 | 1,516 |
| Product alone with native down, $D_{00}\ne D_{01}$ | 66 | 943 | 1,009 |
| Both of those tests positive | 47 | 706 | 753 |
| Original end-to-end down contrast, $D_{00}\ne D_{11}$ | 138 | 1,629 | 1,767 |

Either isolated change mattered in 1,772 rounds. In ten of them changing both restored the original result. Five other rounds changed only when both changes were applied together. Thus $1772-10+5=1767$. With the grid product fixed, changing down affected 1,524 rounds. Changing products under grid down affected 1,007. The original 331 of 471 product-equal failures were reproduced. These are round-level intersections. Individual affected coordinates cannot be apportioned from the counts.

## Which transfer should we keep?

On the 2,070 natural rounds and 16 forced cases, gather and both hybrids matched every stage, including both joint and split replay on all 1,413 pairs. Each passed six invalid-route rejections and immediate valid recovery. Tagged projections and all complemented staging buffers matched. The timing code checked every timed routed output. No failed candidate or missed round was removed.

| Changing inputs | Rounds | Gather | Packed | Direct | Gather / packed | Gather / direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, singleton | 100 | 245.564 | 202.231 | 216.500 | 1.214× | 1.134× |
| Dense, singleton | 571 | 251.295 | 206.633 | 221.709 | 1.216× | 1.133× |
| Short, pair | 73 | 527.166 | 363.061 | 397.398 | 1.452× | 1.327× |
| Dense, pair | 1,326 | 527.655 | 357.175 | 394.420 | 1.477× | 1.338× |

Clock unit is µs per routed round, taking the median of eight whole-sequence times divided by the number of rounds. Each comparison has one untimed warm pass. Every adjacent pair reverses order. A gain requires all eight paired differences to favor the candidate and the median difference to exceed the larger within-arm range. A loss applies the symmetric rule. Other outcomes remain unresolved. Use the four changing-input populations for the decision. The 32 repeated replays of a single round in each population are separate cache controls.

Warmed clocks include input copies, graph submission, route flag readback, preservation of each output and a stream fence. The live model and comparison bank remained resident during timing for all arms. Timed outputs were compared outside the clock. These clocks exclude graph preparation, routing gate, shared network and remaining decoder. They do not establish whole-generation performance or performance in a bank-free deployment.

All four changing populations ranked packed, direct, gather from fastest to slowest. Each pairwise comparison cleared the rule in all four. The narrowest margin was packed versus direct on short singletons, median paired saving 15.16 µs per round against 15.01 µs of range. On repeated inputs, direct versus packed was unresolved in all four comparisons. Packed versus gather was also unresolved on repeated short singletons.

On changing pairs, packed's two separate singleton calls took 450.855 and 439.114 µs versus 363.061 and 357.175 µs jointly (short then dense). Direct split took 459.305 and 470.258 µs versus 397.398 and 394.420 jointly. Both hybrids cleared the matched rule on both windows. Gather remained unresolved on both. The observation concerns execution of both rows when both are already scheduled. It gives no credit for generating a discarded guess. [Block records](evidence/trial-11.json) · [Decisions and ranges](../../coordination/WP-0107/summary.json).

### Memory and setup

The [isolated resource passes](evidence/trial-9.json) started at the same 6,837,998,592 allocated bytes and returned to that level. Incremental peak Torch allocation was 478.445 MiB for gather, 478.444 MiB for packed, and 58.444 MiB for direct. The direct source added zero bytes for a second bank, versus 420 MiB for both packed sources. Incremental reserved peaks were 500, 500 and 80 MiB. Non-Torch driver allocations are outside this comparison.

After first use, preparing the bank took 1.563 ms for gather and 1.563 ms for packed. Direct selection of existing references took 0.014 ms. Constructing both graphs including three warm passes took 11.795, 12.710 and 20.478 ms for gather, packed and direct. Dropping the graphs and source references plus stream synchronization took 0.215, 0.139 and 0.165 ms respectively, before separate garbage collection and cache release. These are single observations with fixed order. No steady-state crossover follows.

**Recommended next comparison.** Keep packed as the speed control and direct as the lower-memory contender. The strongest new test is a single custom projection at width 1,280 using an explicit 32-stripe fold with half-to-half joins. First verify its emitted arithmetic and held-out probe words, then repeat all seven stages before considering timing it against either hybrid. An exact single-stage result would still leave the 896-wide down projection and joint graph to verify. No new kernel, serial integration or production release follows from these findings.
