# What occupied the stock OCR worker before the next GPU issue?

WP-0059 | Archive analysis of one ordinary-depth Baidu generation on Windows

The archive identifies where the worker was running and where it blocked. For MLP-labeled successors, one clock model isolates the gate projection as the largest enclosing source expression. For router-QK successors, the worker visited the Windows heap inside the qualified running interval. The three longest earlier waits have a different signature. Their worker stacks contain frame walking and filesystem calls, and their ready events contain storage I/O completion. The evidence supports investigating measurement cost before choosing a decoder optimization.

## Population and clocks

The original unmodified BF16 checkpoint was `0480966938291445591f69f08a13b041c073a96a`. One exposed WP-0015 dense page at batch one matched all 363 archived IDs, the page, text and native stop. The capture covers decode forwards 201 and 202 from that single generation. The original runtime recorded shapes, CUDA activities and native scope callbacks, with operator stacks, module tagging and memory profiling disabled. The worker was PID 9300, TID 20168. All 6,974 recorded device intervals are disjoint, in context 1 on device 0, stream 7. This study performed zero OCR or hardware calls. [Capture plan](evidence/plan.json) · [Input pins](../../coordination/WP-0059/inputs.json)

Let a gap run from device completion `e` to the next device start `s`. On the host clock let `a` be the next activity’s launch entry and `f` the minimum launch entry across **all** activities from that successor onward. The host/device shift δ lies in [ℓ,u]. The primary interval is [−10,646,104,154] ns. Two scalar read fences in the same capture narrow it conditionally to [−10,646,5,256] ns. The host-to-QPC shift lies in [v,w], of width 4,400 ns. These assumptions yield three different quantities.

1. For fixed δ the pre-issue duration is max(0, min(s−e, f−e−δ)). It decreases with δ, so its minimum is **L = max(0, min(s−e, f−e−u))**.
2. The times before any future issue *common to all admissible placements* form **C = [e+u+w, min(s+ℓ,f)+v)** in QPC coordinates. This follows by taking the latest feasible left edge and earliest feasible right edge. Empty intervals contribute zero. For chair gap 76, correlations 1003→1018, primary L is 901,550 ns and |C| is 897,150 ns. Their difference cannot be located by a point-sample join.
3. Intersect C with **[a−τ+w, a+v)** to obtain terminal window B for nominal horizon τ. Within B, **J** comprises exactly those points where the worker was scheduled running, the robust innermost native range matched the successor label, and it was outside all recorded CUDA APIs. All predicates must hold simultaneously. Report full C separately. A label on the successor alone supplies none of these three predicates.

The duration of the intersection over offsets can be smaller than the smallest feasible duration. For example, a 4 µs interval sliding through 4.4 µs has no common point and retains its length in every placement. The independent review additionally estimates a shift-invariant lower duration from a host common core, then optimizes one common host-to-QPC shift. It obtains 39.229 and 40.064 ms in the two scalar cohorts at 100 µs. Those durations cannot locate the instruction samples. The canonical result below uses common points. [Frozen protocol](../../coordination/WP-0059/protocol.md) · [Independent construction](review/reconstruct_wp0059.py)

## Time and sample denominators

Across **6,973** gaps and all labels, ΣL is **193.479153 ms** primary and **592.897801 ms** scalar. Each calibration includes 780 MLP and 1,032 router-QK target gaps, including empties. The table uses the 100 µs horizon. Its sample columns give **exactly resolved leaves / all point samples**. Every sampled point in these terminal B windows happened to be scheduled running. Durations are rounded to three decimals for display.

| Clock | Successor | ΣL (ms) | Nonempty B | B (ms) | J (ms) | Samples in B | Samples in J |
|---|---|---:|---:|---:|---:|---:|---:|
| Primary | MLP | 55.997 | 211 | 10.948 | 10.265 | 0/9 | 0/9 |
| Primary | Router-QK | 51.718 | 80 | 3.644 | 3.495 | 1/2 | 1/2 |
| Scalar | MLP | 108.346 | 755 | 49.265 | 35.675 | 1/40 | 0/30 |
| Scalar | Router-QK | 107.225 | 1,026 | 51.081 | 35.549 | 7/46 | 7/34 |

The one resolved scalar MLP terminal leaf, a performance-counter query, falls outside J. Inside scalar router J, the seven exact leaves include one `RtlAllocateHeap`, two `RtlFreeHeap`, one `memset`, one precise system-time query, one run-once execution and one SRW-lock release. Only the allocation leaf survives primary calibration. The other 27 scalar router samples resolve to modules. For scalar MLP, 29 of the 30 J samples resolve to modules and one remains unresolved. A single resolved instruction pointer has zero continuous-time lower bound. [Sample populations](evidence/sample-denominators.json) · [Image and RVA witnesses](evidence/sample-symbols.jsonl.gz)

| Clock | Successor | Forward | J at 25 µs (ms) | J at 100 µs (ms) | J at 250 µs (ms) | J in full C (ms) |
|---|---|---:|---:|---:|---:|---:|
| Primary | MLP | 201 | 2.175 | 5.843 | 7.539 | 7.934 |
| Primary | MLP | 202 | 1.864 | 4.421 | 5.006 | 5.286 |
| Primary | Router-QK | 201 | 0.692 | 1.669 | 2.282 | 2.834 |
| Primary | Router-QK | 202 | 0.739 | 1.825 | 2.688 | 2.812 |
| Scalar | MLP | 201 | 7.680 | 18.612 | 21.955 | 22.934 |
| Scalar | MLP | 202 | 7.803 | 17.063 | 19.077 | 19.694 |
| Scalar | Router-QK | 201 | 10.226 | 17.866 | 18.703 | 19.589 |
| Scalar | Router-QK | 202 | 10.106 | 17.683 | 18.971 | 19.389 |

Earlier in full C, primary MLP has **15.951 ms running and 38.581 ms waiting**, and router has **7.700 ms running and 43.168 ms waiting**. Scalar MLP has 65.737/38.595 ms and router 58.822/43.318 ms. In the terminal 100 µs, MLP has zero measured waiting on either clock and router has 0.016912 ms. Ready, unknown, running API residence and uncertain edges are retained at integer precision. Widening the host bracket by another 500 ns on each side leaves primary J at 10.055/3.415 ms and scalar J at 34.883/34.524 ms. [Full scheduler and per-forward results](evidence/time-summary.json) · [Clock sensitivity](evidence/clock-sensitivity.json) · [Keyed partitions](evidence/attribution-rows.jsonl.gz)

## Which instructions or source sites can be identified?

The original Kineto export supplies **22,454** same-thread CPU operator occurrences. External ID and event index are each unique; the common record-function ID cannot identify an invocation. Bindings retain trace hash, PID/TID, start/end, shape, stride, dtype, direct parent and all enclosed child spans. For all 156 MLP calls the ordered root operations matched gate projection, SiLU activation, up projection, elementwise product and down projection. The gate and up weights have identical shapes. Their identity depends on evaluation order in the pinned `DeepseekV2MLP.forward` expression as well as the observed sequence. For all 24 router calls the 57 roots matched both projection/normalization paths, the rotary application and the output transforms. Repeated `linear`, `mul` and `to` require the surrounding sequence and enclosing occurrence. A name alone cannot distinguish query from key or gate from up. For example, in occurrence 41, `mm` External ID 5565 is inside `matmul` 5562 and `linear` 5558, the gate, whereas occurrence 131 includes transpose 17056 inside up-projection linear 17055. [Pinned function locators](../../coordination/WP-0059/inputs.json) · [Binding predicates](bind_sites.py) · [All occurrences](evidence/operators.json.gz) · [Child-to-root mapping](evidence/operator-site-map.jsonl.gz)

| Clock and target | J (ms) | Time localized to a source expression (ms) | Time localized to an innermost operator name / a particular occurrence (ms) |
|---|---:|---:|---:|
| Primary MLP | 10.265 | 8.449 | 5.894 / 5.894 |
| Primary router-QK | 3.495 | 2.549 | 1.888 / 1.799 |
| Scalar MLP | 35.675 | 22.530 | 14.176 / 14.176 |
| Scalar router-QK | 35.549 | 17.619 | 10.662 / 10.340 |

Adjacent equal labels can survive eroding clock edges even when the transition between two identically named *occurrences* cannot be placed. Each column measures a separate partition of the same J. Summing parent, child and GPU durations would count overlapping time repeatedly. Of the 156 MLP calls, 132 were routed expert calls, 22 were shared and two were dense. At scalar 100 µs those groups contribute 28.802, 6.263 and 0.609 ms of J respectively. The two long MLP waits both belong to the shared group. [Invocation and caller strata](evidence/context.json) · [Per-gap operator partitions](evidence/operator-rows.jsonl.gz)

For an exclusive categorical claim on J, let K(q) contain every category compatible with the evidence at instant q. The indicator of a singleton {c} is at most the true category indicator, which is at most the indicator that c belongs to K(q). Integration gives lower and upper residence bounds. A contradiction K(q)=∅ would invalidate the inference. Unclassified points admit every feasible category. A winner requires one lower bound to exceed every competing upper bound.

In primary MLP, the gate-projection lower bound is **6.255789 ms**. Assigning all 1.815648 ms of unclassified residence to the strongest rival, the down projection, gives an upper bound of **2.798322 ms**. The gate wins this source-range comparison in both forwards. In scalar MLP the gate’s 7.081732 ms lower bound overlaps the up projection’s 19.395608 ms upper bound. Neither router comparison separates the candidates. At scalar 100 µs, query/key normalization contain 4.498/4.243 ms and rotary application 2.660 ms. [Forward-specific bounds](evidence/operator-summary.json)

Exclusive function cost remains unidentified even inside a uniquely bound source range. Two executions can have the same recorded `mm` span, wall endpoints and point samples while unobserved intervals are spent in ATen dispatch in one and instrumentation or library bookkeeping in the other. The 520 native wrapper pairs were recovered. Their guaranteed external callback brackets had zero intersection with the target J. The callbacks enclose these leaf target tags by construction. In-range callback tails, per-op recording and allocator work remain compatible with the data. The exclusive lower bounds from the visits alone are zero. The handoff’s suggested observer-share threshold and the proposed routed-loop ranking remain untested. [Observer brackets](evidence/observer.json) · [Independent source critique](../../agent-reports/eld-owner-probe/WP-0059/004_2026-12-08_review_eld-owner-probe.md)

## What the three waits reveal

| Entire worker wait | Source residence across admissible host shifts | Next ready event and remaining uncertainty |
|---:|---|---|
| 16.847900 ms | Shared-expert gate `linear → matmul → mm`, External IDs 5558 → 5562 → 5565. Closest user image is cuBLASLt. | Storage I/O completion signature. No observed stream activity can intersect the wait on either clock. |
| 20.342600 ms | Shared-expert up projection `linear → t`, IDs 17055 → 17056. Closest user image is torch_cpu. | Same completion signature. No observed stream activity can intersect on either clock. |
| 35.247100 ms | No recorded ATen span can intersect. In router occurrence 156, `mul` 20293 ends 83.0–87.4 µs before the wait, and `slice` 20294 begins 171.7–176.1 µs after it. Both are rotary application sites. | Same completion signature. One device activity has a possible primary-clock edge intersection. The scalar envelope excludes it. |

All three full wait intervals lie outside recorded worker CUDA APIs. The scheduler reason was `Executive`. Switch-out and subsequent switch-in link to the same worker blocking stack; they give one stack witness. The primary worker-image decoder left the kernel frames unresolved. ETLX’s per-code-address module metadata resolves the 36 kernel frames on each blocking stack. Each includes `RtlWalkFrameChain`, two `IofCallDriver` frames, NTFS, Filter Manager and a kernel wait export. `KeWaitForMutexObject` and `KeWaitForSingleObject` share the same entry and unwind extent. **The PC cannot distinguish those names or establish a mutex.** On each ready event, the shared 16-frame kernel prefix contains two `IofCompleteRequest` frames, NTFS, ClassPnP and Storport. The worker waited **72.437600 ms** in total across these three events. The recorded native expression localizes the suspended call; the kernel and DPC stacks give evidence about activity during suspension. [Wait times and source neighbors](evidence/wait-witnesses.json) · [Build-bound kernel PCs](evidence/page-02-kernel.json) · [Per-wait window intersections](evidence/context.json)

The saved 35 ms intentional-sleep control produced a **35.322800 ms** wait with a multiple-object wait stack. It also had a DPC ready flag; its recorded kernel prefix lacks the page’s storage-completion pattern. A ready header identifies interrupted context only. A flag alone could not distinguish these two cases. The archive contains no decoded worker hard-fault/page-in or object-identity event linking an individual request or file. A first-user PC and a local unwind candidate are available for each wait; those three worker modules lack archived CodeView identities. Raw wait-mode bytes were unqualified and unused. The evidence identifies a common storage-completion path while the blocking worker stacks include frame walking. It cannot tell which file was involved, whether the origin was a hard page fault, why the frame walk ran, or how often this path occurs in ordinary OCR. [Control stack](evidence/control-01-kernel.json) · [Original control decode](evidence/control-waits.json) · [Unqualified observations](../../coordination/WP-0059/attempts.json)

## Decision and smallest distinguishing observation

Keep ordinary stock as the performance reference. The next useful question is whether recording worker stacks induces or magnifies the filesystem waits. A separate release could first compare a known compute/wait control with stack walking enabled and disabled, keeping the sampler/output schedule and prehistory fixed. Qualify the stack-to-event association and record what permits a worker fault or I/O request to be joined to its completion. If the control qualifies and a page study is separately admitted, predeclare mutually distinguishable dispatch and instrumentation boundaries for the gate/heap question and check observer perturbation itself. Retain the original 363 IDs, text, source page and stop. Performance would require counterbalanced **ordinary** synchronized wall time, preset spread/gain criteria, all failed pages and amortized setup. A reduced duration in the instrumented window alone would not establish a speed gain. No optimization, new capture or successor was released.
