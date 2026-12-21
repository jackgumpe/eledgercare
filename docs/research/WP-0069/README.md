# What holds up the next token on native Linux?

The [team decision](../WP-0068/README.md) put measurement first. On six previous resident reads of the same dense synthetic page, a median 17.429 s followed first token selection. Those clocks cannot distinguish time issuing operations from time waiting for their results. The immediate question is whether a particular section of the unchanged decoder repeatedly takes a large share of the interval to the next host decision, and what overlaps that section.

This is a diagnostic on one host, one process, one page and a deliberately selected region. No intervention is being tested. A concentration of time identifies a place to investigate. It gives no estimate of the effect of rewriting it.

## Keep the comparator intact

Use [the earlier Linux protocol](../WP-0065/README.md), [runtime](../WP-0066/README.md) and [validated witness](../WP-0067/README.md) with the [new schedule and resource envelope](../../coordination/WP-0069/plan.md). No edits to those sources. [The worker](diagnostic.py) carries the complete WP-0067 observer through every call and checks each output against its saved canonical file, including warm-up. A page clock runs from the synchronized input boundary through durable output and final synchronization. Include monitoring in all page times. Archive extra diagnostics afterward, within slot watchdogs. The native generator remains unmodified.

| Slot | What changes |
| --- | --- |
| 0 | One separate A.pdf warm-up, excluded |
| 1 and 4 | Ordinary run |
| 2 and 3 | Add a local Python line event at the existing host choice |
| 5 | Add fixed source boundaries over eight matched steps |
| 6 | Same host boundaries plus a process-local GPU trace with two flanking steps on each side |

Compare the mean page time of 2 and 3 with 1 and 4. Both groups have mean order 2.5, so a linear order effect cancels in their difference. Nonlinear drift and carryover need not cancel. Compare the same eight positions in 5 with the mean of 2 and 3, then 6 with 5. Report signed relative changes as later instrumentation time divided by its comparator minus one. No pooling with previous packets. One host trace and one activity trace cannot estimate run-to-run variance. A failed, divergent or absent slot invalidates a complete comparison. Preserve partial records and all attempted slots.

## What a step contains

Let j be the zero-based choice number, starting at the first post-prefill selection. Timestamp t[j] in monotonic nanoseconds at [line 1177](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1195), after the native conversion to a host integer. Selection 0 begins the first interval. Selection 363 is the stop token and only ends an interval. The j-th interval [t[j], t[j+1]) contains the forward for accepted token j at absolute position 279+j and preparation and selection of the next ID. The running Python thread's CPU clock includes active polling. It cannot identify useful CPU work by itself.

The sampled positions 477…484 include 479, 480 and 481 where block width and padding change. Choose them before seeing any timings. Each step has 12 attention entries, 11 expert-routing passes with six expert calls each, and one output head. [Timing anchors](timing.py) partition host elapsed time by successive source locations. The 355 internal boundaries are 12×12 attention entries and subdivisions plus 11×19 expert subdivisions plus two head/choice boundaries. Reject changed order, layer, count, decision ID, position or stop. A position is implied by the decision ordinal and independently checked by the original witness. Line 510 has two bytecode line starts. The measurement ends the main cache update at entry into the rotary helper instead.

- [Attention](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L380-L417) separates the index append, full summary preparation through the first score multiply's entry, score and mask work, live selection, attention mask, casts, dense attention and related projections. The summary interval includes invocation and setup. It cannot isolate only reusable rows.
- [Experts](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L824) separate gating, sorting and packing, the host count read, loop overhead, six individual calls, combination and the shared expert. The expert-call interval includes the native per-expert projection arithmetic and its dispatch. A count read can wait on earlier GPU work. Timing it does not assign that earlier work to the read.
- The residual label `between` includes unclassified operations, including the dense layer's feed-forward work. Boundaries include callback overhead. The original observer is never disabled. Its own cost cannot be removed by comparing these arms.

## Interpreting GPU overlap

[The collector](activity.cpp) registers a monotonic timestamp callback, system thread IDs and CUPTI activity buffers on the last call. Enable at position 475 after native selection. Disable and flush at 487. No new per-operation barrier or forced incomplete flush. Exclude both ends from analysis. Use the existing installed CUPTI 13.0.85 headers, with the CRT include from the locked Triton installation. The callback writes fixed-width rows in memory only. Reject dropped records, collector errors or capacity overflow. The archive is gzip of little-endian sequences of seven unsigned 64-bit integers. In order these are kind, start ns, end ns, stream or host thread, detail, correlation and auxiliary value. Kinds 1–3 are concurrent kernel, copy and memset. Detail is zero for kernels or byte count for transfers. Auxiliary is the copy direction for copies or device ID otherwise. Kinds 4 and 5 are runtime and driver calls with callback ID and return value. No kernel arguments, pointers, tensor values or performance counters are collected.

[Replay](replay.py) requires valid endpoints, bracketing GPU and issuing-thread activity, kernels and both API kinds in each sampled step, eleven 512-byte device-to-host transfers and at least one eight-byte transfer per step. These are coverage checks. Width alone cannot identify a payload. CUPTI maps device timestamps onto the host clock by interpolation. Report overlap rather than asserting exact per-kernel causation.

For an interval I, let G and A be the unions of recorded device activities and issuing-thread runtime/driver calls. Compute their durations inside I by merging overlapping intervals and subtracting cumulative lengths at I's endpoints. Splitting I at every change of membership gives four disjoint durations. If g and a are the two covered durations, n is time covered by neither, and d is total duration, overlap is g+a+n−d. For a ten-unit interval with eight device units, six API units and one unit with neither, five are shared. Summing eight and six would double-count five. Consecutive half-open host spans telescope to the complete step time. An early kernel can overlap a later host operation. No recorded device work does not prove device-wide idleness or that all uncovered time can be saved.

## Decision and offline checks

Report all sites, the largest repeated named host interval, the mix of covered time, and whether that interpretation survives the second trace. Compare the order in both traces and individual steps. If a ranking depends on the trace, unmatched activity, or timing displacement comparable to the separation, withhold a specific cause and recommend a narrower diagnostic. A consistent large region supports **one comparison** on a matched prefix. A causal claim would need a later controlled change with page-level parity. Counts, slopes and Windows timings cannot establish it.

From the repository root, use `python3 -I -B docs/research/WP-0069/check.py` on CPython 3.12. It compiles frozen text to inspect line tables without executing model code, exercises real monitoring events on stand-alone fixtures, and replays the prior offline regressions. After publication run `python3 -I -B docs/research/WP-0069/replay.py`. Only the chair may run [build.sh](build.sh), the [single-use lease](timing_lease.py) or any device work under the [assignment](../../coordination/WP-0069/assignment.md).

## B1 correction before any device run

[Opus /001](../../agent-reports/eld-owner-probe/WP-0069/001_2026-12-21_review_eld-owner-probe.md) noted that an otherwise healthy partial buffer set could pass the counts. A successful default flush can withhold a buffer containing incomplete records. The snapshot now also requires zero outstanding buffers after the native call's final synchronization. Each successful allocation increments the balance, a refused request cancels the increment and sets a fault, and completion decrements only after parsing and releasing the buffer. The standalone fixture with three otherwise admissible rows now rejects a balance of one and accepts a balance of zero. The worker also validates all seven loaded code objects before warm-up. No change to the measurement positions or arithmetic.
