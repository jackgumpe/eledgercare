# GPU scheduling on real decoder rows

**The team moved dynamic expert selection onto the GPU and preserved every checked BF16 value in the gather design.** On six measured real-input cases, the routed portion of layer 1 ran 2.53–2.97× faster than native dispatch. Pairing two rows provided no resolved gain over two calls of the improved singleton on any timed natural pair. The custom projection grid passed the constructed routing checks and failed numerical equivalence. No full decoder used either new schedule.

## Which capability did the team demonstrate?

The [predeclared experiment](../../coordination/WP-0105/plan.md) carries the model, proof of slot assignment, timing rule and counterexamples. The earlier [architecture comparison](../WP-0104/device.md) questioned whether dispatch would work when experts differ. Jack prioritized that capability over the earlier preference for fixed feed-forward pairing. We tested native Linux on one RTX 5070 Ti with PyTorch 2.13.0+cu130 and one reviewed release.

At zero-based layer 1, the first routed layer, each row selects six of 64 experts. Native code returns counts to the CPU and loops over occupied experts. [Gather](resident.py) reads the IDs on device, copies the six or twelve selected weight sets one projection at a time and applies the same width-one linear calls. [Grid](slot.py) indexes the bank directly in custom Triton programs. Both use fixed CUDA graphs with changing inputs. The host submits a graph, checks a single validity flag and receives independent outputs. The GPU decides which weights to use. The new schedules do not remove all CPU synchronization.

The two serial controls and original predictive pass matched [WP-0103](../WP-0103/findings.md) on each synthetic three-page window, including all recorded retained fields, position and staged commitments. During predictive generation we observed eleven routed layers. Only after all six complete generations did we replay the first routed layer on disposable inputs. The gate replay and reconstructed native outputs matched the captured boundaries. The first real comparison for each row was a singleton bank calculation checked against native routed and combined outputs. It supplies the intermediate reference. Intermediate tensors from the unmodified generator were not individually recorded.

| Population | Rounds | Physical rows | Gather failures | Grid failures at any stage | Grid failures at final output |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short w09 | 173 | 246 | 0 | 158 | 25 |
| Dense w02 | 1,897 | 3,223 | 0 | 1,793 | 426 |
| Forced routes on real weights | 16 | 30 | 0 | 16 | 5 |

One round has one or two physical rows. Seven stages contribute 31,744 BF16 words per row. Gather matched all **110,119,936 words on real routes** plus 952,320 on the forced cases. Comparisons include rejected guesses. Split replays on the paired subset are additional checks, excluded from those denominators. Both designs passed 16 tagged cases covering all 64 experts in each paired position and rejected six invalid cases apiece. The paired CPU counts control matched all 1,413 reduced pair outputs.

### The grid failed even on a singleton

The first observed difference occurred on the forced singleton at gate projection slot 2, coordinate 71, using zero-based indices. Native BF16 word `0xbd31` represents −0.043212890625. The grid produced `0xbd30`, or −0.04296875. In total, **1,951 of 2,070 real rounds** changed somewhere. The final combined output differed on 451 rounds, at 1,784 of 4,440,320 output coordinates. Looking only at the last stage would have missed many errors. Grid timing was withheld.

| BF16 coordinates changed by the grid | Gate projection | Up | SiLU | Product | Down | Weighted sum | Final |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| w09 | 103 | 140 | 96 | 217 | 2,407 | 405 | 149 |
| w02 | 1,552 | 1,661 | 1,487 | 2,851 | 31,535 | 4,097 | 1,635 |
| Forced | 24 | 16 | 24 | 36 | 405 | 104 | 19 |

For **both** schedules, a twelve-slot replay and two six-slot replays produced identical packed stage digests on every tested pair. A singleton already fails in the grid. These observations rule out a requirement for two-row interaction to trigger that error. The grid accumulates products in 128 lanes and reduces across lanes. Different FP32 accumulation order is plausible. We did not isolate the native reduction tree, and uniform tagged columns cannot disprove every addressing bug. Preserve this negative result.

## How often could expert reuse help?

Across both windows 9,630 of 15,389 layer-level pairs were disjoint (62.58%). Keep the two populations separate when generalizing.

| Window | 0 common | 1 | 2 | 3 | 4 | 5 | 6 | Mean common |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, 73 attempts × 11 | 548 | 128 | 53 | 28 | 15 | 24 | 7 | 0.672 |
| Dense, 1,326 attempts × 11 | 9,082 | 3,315 | 1,204 | 540 | 222 | 170 | 53 | 0.644 |

With overlap $m$, a pair calls twelve experts and touches $12-m$ distinct weight sets. Even a perfect once-per-pair reader would eliminate only $9{,}939/(12\times15{,}389)=5.382\%$ of these logical complete weight-set reads in this mix. This is neither measured traffic nor a speed limit. The gather path explicitly stages matrices and gets no explicit tile-sharing credit.

## Timing the isolated routed computation

Median microseconds per call below are medians of eight block durations, each divided by 16. Each measurement uses precomputed gate outputs and includes input copies, dispatch, the three expert projections, activation and multiplication, ordered weighting and reduction, output preservation and stream completion. The paired host control returns two counts in one copy. Split executes the eligible singleton graph twice. The last column divides the native median by the corresponding gather median.

| Input and round start | Common | Native | Paired counts | Split gather | Gather | Ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| w09 single 1 | — | 702.61 | — | — | 236.47 | 2.97× |
| w09 miss 13 | 0 | 1,416.74 | 1,303.81 | 523.35 | 553.27 | 2.56× |
| w09 hit 52 | 0 | 1,330.92 | 1,228.95 | 523.28 | 514.45 | 2.59× |
| w02 single 1 | — | 691.42 | — | — | 234.42 | 2.95× |
| w02 miss 13 | 0 | 1,351.25 | 1,255.30 | 524.17 | 534.81 | 2.53× |
| w02 hit 67 | 0 | 1,397.14 | 1,257.09 | 521.56 | 523.01 | 2.67× |
| Forced disjoint | 0 | 1,360.40 | 1,227.48 | 526.04 | 521.58 | 2.61× |
| Forced two | 2 | 1,399.79 | 1,250.50 | 512.61 | 492.20 | 2.84× |
| Forced aligned | 6 | 1,369.44 | 1,263.48 | 515.30 | 429.63 | 3.19× |

Gather passed the prespecified rule against native in all nine cases, winning all eight blocks per case with median paired savings above the larger within-arm range. Against native, paired counts cleared that rule only on the forced two-common case. Against split gather, one twelve-slot graph cleared it only on the forced fully aligned pair. All four natural timed pairs were disjoint. No natural nonzero-overlap pair was timed. On forced disjoint, a single pair replay beat split in four blocks. The median paired saving was 0.68 µs against a 95.39 µs range. The fully aligned case saved 85.15 µs against a 46.67 µs range. This tiny population cannot identify a cache effect.

These are warmed repeated-input segment measurements. Graph submission, changed dispatch and extra weight copies vary together. The share attributable to each is unresolved. Gate selection, shared expert, attention, graph setup and teardown, page handling and output generation lie outside these clocks. Packing the 420 MiB bank took 1.39 ms. Gather and grid setup took 8.72 and 3.16 ms after the marker test had a chance to warm the compiler. The GPU series took 484.39 seconds including controls, audit and verification. A large ratio at one layer gives no whole-page speed estimate.

## The next discriminating experiment

**Start with a reversible serial-only replacement at layer 1.** Keep the native gate, shared expert, precision and callbacks. Compare the original serial generator with the singleton gather replay installed at that layer on both saved windows. Keep the other ten routed layers unchanged. Use matched order reversals, full retained checks, a first-use clock and a separate warmed wall clock. Charge graph setup, teardown, residency and every validity fence. A changed byte rejects it. A gain that fails to exceed repeat variation on either window leaves deployment unproven.

A simple bound motivates that scope. If all eleven layers required simultaneous full duplicate banks, the banks alone would add $11\times420=4{,}620$ MiB. The maximum observed predictive reservation was 7,666 MiB. If both footprints were additive, 12,286 MiB would leave just 2 MiB under the 12 GiB cap before scratch. The actual all-layer peak remains unknown. Test one layer first. If the segment gain disappears in context, return to the [fixed feed-forward alternative](../WP-0104/independent.md). If it holds, give the improved singleton to serial before reassessing predictive pairing. Neither successor is released.

## Reproduction

[Release](../../coordination/WP-0105/release.json) · [Source acceptance](../../coordination/WP-0105/source-review.json) · [Lease return](evidence/return.json) · [All stage records](evidence/trial-6.json) · [Raw time blocks](evidence/trial-7.json) · [Summary](../../coordination/WP-0105/summary.json). Exact reviewed source `c9e0a9f56840d1c48da2a7089395061e192d796b`, sole release `674b8f1f1b587fd39f4e78b793106db29f665cd3`, frozen evidence and two readers `c767bfe10bd7079b31201b02243064927adbf488`. No input data or expert weights are needed to check the stored counts and hashes. Recomputing the original tensor comparisons would require another authorized hardware execution.

```sh
python3 -I -B docs/research/WP-0105/check.py
python3 -I -B docs/research/WP-0105/recount.py | diff - docs/coordination/WP-0105/summary.json
python3 -I -B docs/research/WP-0105/crosscheck.py | diff - docs/coordination/WP-0105/crosscheck.txt
```
