# One Triton gate matched every checked word and reduced routed time

**Can we replace the native gate calculation without losing a single BF16 bit?** The original grid differed from native at 1,655 gate words across 1,116 natural rounds. The explicit 32-stripe Triton gate differed at **zero of the same 18,649,344 gate words**. It also gave the lowest warmed time on both synthetic windows at both replay widths. The time per routed round fell 11.3–12.6% against packed, our prior speed control. Direct retained its memory advantage.

This result applies to the first routed layer of one frozen Linux checkpoint on one RTX 5070 Ti. The new kernel supplied no tokens to the generator. The two three-page synthetic windows and coordinate selection are inherited. The new cancellation tests are fresh. More pages, other layers, other devices, other builds and complete generation remain untested.

## The mechanism and the test

A row selects six experts. Each expert has a gate matrix with 896 outputs and 1,280 inputs. This is the gate inside the expert, after routing. The [packed and direct controls](../WP-0107/findings.md) both stage selected weights and call native one-row linear operations. Packed takes weights from a second contiguous bank. Direct uses the original tensors. The candidate reads the gate weights from the packed bank and forms the dot products in one kernel. It keeps the other two packed projections, SiLU, product, route weighting and shared addition unchanged. See the [frozen equations, proof, bounds and protocol](../../coordination/WP-0108/plan.md).

For one input row $x$ and one selected weight row $w$ let $t_i$ be $w_i x_i$ rounded to FP32. Let $\oplus$ denote nearest-even addition in FP32. Lane $s$ starts at $t_s$ and performs 39 ordered updates using indices $s+32h$, $h=1,\ldots,39$. The 32 resulting sums successively combine opposite halves at distances 16, 8, 4, 2 and 1. Lane zero writes the final nearest-even BF16 value. Each input column belongs to exactly one lane by its remainder modulo 32. Every merge combines disjoint sets, so the final sum includes every term once in the proposed order.

Take just $t_0=2^{26}$, $t_{32}=-2^{26}$, $t_{33}=1$. Lane zero cancels and lane one carries the unit. The previous grid's adjacent group adds the unit to the negative large term and loses it, leaving zero. Both results follow from the same real expression with different intermediate roundings. On the device, both signs of the constructed case agreed with the new prediction at all 16,128 checked slots and outputs over the two launches.

The [offline PTX](../../coordination/WP-0108/compiled.json) and [both live specializations](evidence/trial-6.json) matched after removing debug annotations. Their cubin hashes also matched the chair's offline build. The [register trace check](gate108.py) followed load addresses, 40 multiplications, 39 stripe additions, five shuffle additions, one conversion and a lane-zero store. It rejected all eleven deliberate PTX alterations in the [tests](gate108_test.py). This checks the compiled PTX and the identity of the generated binaries. It does not prove which instructions implement the **native** path.

### Attempts to falsify the explanation

- **Numerical probes.** Rotate the 22 earlier probes across every output, change the position within a tile, reverse expert order and use a second scaled row. The 4,096 fresh triples exclude both earlier fits, their holdouts and the explicit three-column panel. Testing all three placements of the unit distinguishes the old and new predicted orders on 2,678 triples. Four of the 22 panel probes also distinguish them. Native and custom results each matched all 1,161,216 expected BF16 words including repeated placements and zero padding. The old order here is a prediction. [Recorded tape](evidence/trial-7.json) · [Verifier](probes108.py)
- **Address and write coverage.** The 33,410 synthetic launches checked 296,948,736 output words under alternating poison patterns and 2,138,240 guard words. No mismatch, retained poison or guard change occurred. All columns and outputs were tested for 12 experts. Additional spot columns covered all 64. These checks cannot exclude a common permutation of inputs and weights or an error specific to untested data. [Batch records](evidence/trial-8.json) · [Verifier](stores108.py)
- **Known failures.** All 139 previously selected gate coordinates now match native. At expert 4, slot 2, output 71 of forced-one, the new word was 0xbd31, equal to native. The previous grid gave 0xbd30. The 139 examples were selected because of prior disagreement. The full population below is the relevant denominator.

## Did equality survive the complete layer?

Each natural round contains one or two physical rows. Keep discarded proposals. For both windows the six control runs reproduced the retained histories and the two predictive runs matched the earlier route and tensor ledgers. The [audit](evidence/trial-10.json) checked gate, up, SiLU, product, down, weighted routed output and final addition separately. The first five stages contain per-expert values. For a pair, compare joint replay and the concatenated single-row replays against the same reference.

| Population | Rounds | Physical rows | Gate words | Old gate mismatches | New gate mismatches |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short w09 | 173 | 246 | 1,322,496 | 103 | 0 |
| Dense w02 | 1,897 | 3,223 | 17,326,848 | 1,552 | 0 |
| Natural total | 2,070 | 3,469 | 18,649,344 | 1,655 | 0 |
| Additional forced cases | 16 | 30 | 161,280 | 24 | 0 |

Old gate counts come from the [original grid records](../WP-0105/evidence/trial-6.json) at these same inputs. The older 1,951-round figure counted any changed stage of the full grid. Gate alone differed in 1,116 natural rounds. The current gate candidate matched all 111,072,256 stage words in the standard replay of 2,086 rounds, including 16 forced cases. Including controls and split replays, all $3(2086+1413)=10{,}497$ seven-stage comparisons agreed. All 18 invalid replays were rejected and the valid recovery checks passed. These are dependent comparisons on the same inputs.

## Did the speed difference clear the decision rule?

The [clock](evidence/trial-11.json) measured warmed, host-observed microseconds per routed round. Each pass includes input copies, graph submission, validity readback, output retention and completion fence. It excludes setup, route selection, shared branch and the rest of the decoder. Every timed output matched outside the clock. All schedules kept the comparison bank resident. In this run every arm passed every prerequisite. No failed attempt or inconvenient timing was discarded.

| Changing inputs | Rounds per pass | Packed µs | Direct µs | New gate µs | Packed / gate | Direct / gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, single | 100 | 218.776 | 235.350 | 193.574 | 1.130× | 1.216× |
| Dense, single | 571 | 213.241 | 237.384 | 186.270 | 1.145× | 1.274× |
| Short, pair | 73 | 371.171 | 407.467 | 329.171 | 1.128× | 1.238× |
| Dense, pair | 1,326 | 374.460 | 413.470 | 329.088 | 1.138× | 1.256× |

Each column reports a median over 12 complete passes. Rotations and reversals balanced every position. The paired rule requires every pass to favor the candidate and the median paired saving to exceed the larger within-method range. A ratio uses the two separate medians. Its implied absolute difference can differ from the median paired saving.

| Population | Saving vs packed | Larger range | Saving vs direct | Larger range |
| --- | ---: | ---: | ---: | ---: |
| Short, single | 25.122 | 21.028 | 40.458 | 24.774 |
| Dense, single | 25.706 | 12.028 | 45.208 | 15.139 |
| Short, pair | 47.072 | 39.202 | 75.498 | 39.202 |
| Dense, pair | 45.649 | 17.059 | 83.610 | 15.928 |

All units are µs per round. The new gate won 12 of 12 passes in all eight comparisons. The narrowest clearance was 4.094 µs versus packed on short singletons. Against direct, median elapsed time fell 17.8–21.5%. Packed versus direct remained unresolved for short singletons. The three other changing populations favored packed over direct.

**Pairing and repeated inputs.** For the new gate, two independent calls took 412.213 µs on short pairs and 408.313 µs on dense pairs. Joint replay took 329.171 and 329.088 µs, giving 1.252× and 1.241×. All three methods favored joint replay on changing pairs. This says nothing about the utility of a discarded token. In separate cache controls, repeating one round 32 times left all four gate versus packed comparisons unresolved. Only the pairs cleared the gate versus direct rule there. These range tests are operational criteria within one run. They do not supply confidence intervals for new documents.

## Why memory barely changed

The gate avoids staging $6\cdot896\cdot1280\cdot2$ bytes, or 13.125 MiB per row, for one projection. Up and down still each require a staging buffer. The [separate allocator passes](evidence/trial-9.json) started and ended at the same 6,837,998,592 allocated bytes. The incremental peaks below include both graph widths. Preparation and capture times are single fixed-order observations after warm-up. Capture includes three warm passes per graph.

| Method | Additional bank | Peak allocated | Peak reserved | Source preparation | Capture |
| --- | ---: | ---: | ---: | ---: | ---: |
| Packed | 420 MiB | 478.444 MiB | 500 MiB | 1.556 ms | 12.740 ms |
| Direct | 0 MiB | 58.444 MiB | 80 MiB | 0.016 ms | 19.875 ms |
| New gate | 420 MiB | 478.441 MiB | 500 MiB | 2.444 ms | 14.286 ms |

The 3 KiB peak reduction relative to packed is negligible. Direct used about 420 MiB less. These figures exclude non-Torch driver pools. The clock did not test a deployment without the packed bank. The time difference includes the effects of arithmetic, launches, buffer lifetimes, concatenation and data movement. It does not identify which explains the saving.

## Smallest next test

The up projection has the same dimensions and inputs as the gate. Test the same kernel with the up weights in the same layer. Hold down and everything after it fixed. Compare packed, gate alone, up alone and both projections together. Up alone tests whether the arithmetic transfers. Both together tests whether the second change saves time after the first one is already in place. A single changed stage word rules out that schedule. Apply the same paired rule against gate alone on all four changing sequences before attributing an additional win. Keep direct as the memory control. A fused gate and up design and the different 896-input down projection remain separate questions.

[Reconstructed totals](../../coordination/WP-0108/summary.json) · [Offline reader](recount108.py) · [Independent count check](../../coordination/WP-0108/crosscheck.py) · [Negative tests](../../coordination/WP-0108/negative.txt). The tested implementation is `6123c2f05256d2c3843350cd1a54f34e77b2772e` and the saved series is `2762c8040b73005520bdc342a9ef57e29334963b`. No successor or production change is released.
