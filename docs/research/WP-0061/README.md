# Where Windows sampled the CRC worker

In seven pairs with complete recorder contracts, enabling the three stack requests coincided with **87 to 88 more optimized-CRC samples across seven fixed workloads**. Including the recovered eighth pair gives **−93 to +102 samples**. The sign of the all-pair CRC contrast is unidentified. Other user code and kernel code each have a positive lower bound over the eight retained pairs.

The observation unit is one chronological pair. Each worker completed 512 identical CRC calls on a 4 MiB buffer. The quantity below counts original base profile events on its thread during two compute windows. The earlier comparison found an average of 16.896 ms more running and 3.546 ms more ready time during those windows. Those totals do not identify the time spent at sampled instructions. [Prior control and limitations](../../agent-reports/eld-coordinator/WP-0060/004_2026-12-08_verification_eld-coordinator.md).

## Address and time evidence

The raw ETL reader assigned ordinals starting at zero across all events. On each retained version-2 SampledProfile event it read the unsigned 64-bit instruction pointer and thread ID from the 16-byte payload. A typed decoder and a separate ETLX index checked the pointer, QPC, processor and worker identity. Both decoding paths use Microsoft's installed TraceEvent library. Attached stacks supply optional corroboration. Public keys combine the trace SHA-256 and original ordinal. The public rows carry relative addresses and build evidence. Raw traces and absolute pointers remain private. [Microsoft event schema](https://learn.microsoft.com/en-us/windows/win32/etw/sampledprofile) · [Reader revisions](../../coordination/WP-0061/reader-revisions.json) · [Trace and worker manifest](../../coordination/WP-0061/trace-manifest.json).

The unscored qualification yielded 237 ON and 231 OFF base events, with 39 high-bit addresses in each arm. All 468 pointers were nonzero and matched the second decoding. All 237 ON stack leaves matched, including 161 qualified compute CRC witnesses. OFF yielded 231 mapped pointers with zero stacks. Scored ON/OFF reproduced the historical 2,060/1,865 events and 2,059/0 attached stacks. Of all 4,393 rows, 47 PID/TID matches fall outside the recorded worker lifetime (23/18 scored and 3/3 unscored, ON/OFF). They reconcile the historical counts. All 47 are outside compute at every feasible clock offset and contribute zero worker-lifetime visits to the contrasts. [Qualification](../../coordination/WP-0061/qualification.json) · [Original-event projections](evidence/).

At each event time we checked image lifetime, relative address, local PE header and capture-time PDB GUID/age, and bound the CRC DLL to its SHA-256. DIA gave one 460-byte fragment for the optimized CRC leaf, at half-open RVAs [973856, 974316). The PE unwind entry independently gave both endpoints. The sensitivity adds the 865-byte crc32_z wrapper and the 5-byte RtlComputeCrc32 export. DIA supplied the latter extent, which has no unwind entry. [Build and range evidence](../../coordination/WP-0061/ranges.json).

Scored ON yielded 1,212 singleton optimized-CRC samples inside compute. The published stack-dependent analysis qualified 1,211 witnesses in seven workers. The extra one is p02-1, ordinal 177687 at RVA 973947, with a base pointer and no attached stack. OFF yielded 1,305 singleton optimized-CRC samples. Directly subtracting singleton totals gives only one endpoint because the recovered ON worker contains 194 unresolved compute events.

Four markers bound a common, integer trace-to-worker clock offset in [v,w] for each run. All clocks recorded 10 MHz. A phase [a,b) certainly contains an event at tick q if a ≤ q+v and q+w < b. Membership is possible if q+w ≥ a and q+v < b. C denotes the optimized CRC leaf, H other user code and K kernel code. The lower count sums certain events with that single possible class. The upper count sums possible events that admit that class. Monotonic subtraction of ON [L₁,U₁] and OFF [L₀,U₀] gives [L₁−U₀,U₁−L₀]. Upper counts overlap. Singleton counts plus unresolved equal certain. Certain plus edge plus outside equal the whole-run base count.

## Observed compute samples

| Arm and window | Certain | C singleton | H singleton | K singleton | Unresolved | Edge | Outside this window |
|---|---:|---:|---:|---:|---:|---:|---:|
| ON compute 1 | 811 | 655 | 10 | 30 | 116 | 0 | 1,249 |
| ON compute 2 | 651 | 557 | 6 | 9 | 79 | 0 | 1,409 |
| ON combined | 1,462 | 1,212 | 16 | 39 | 195 | 0 | 598 |
| OFF compute 1 | 734 | 705 | 11 | 18 | 0 | 0 | 1,131 |
| OFF compute 2 | 609 | 600 | 3 | 6 | 0 | 0 | 1,256 |
| OFF combined | 1,343 | 1,305 | 14 | 24 | 0 | 0 | 522 |

Each phase row uses the same whole-run inventory. Combined unresolved fractions are 195/1,462 in scored ON and 0/1,343 in scored OFF. The data include every phase/class denominator, the 18 individual clock brackets, per-run bounds and reasons. [Machine-readable results](evidence/results.json).

## ON minus OFF per fixed workload

| Pair | First arm | C interval | H interval | K interval |
|---:|---|---:|---:|---:|
| 1 | ON | [−15, −15] | [1, 1] | [1, 1] |
| 2 | ON | [5, 6] | [0, 1] | [2, 2] |
| 3 | OFF | [53, 53] | [−2, −2] | [0, 0] |
| 4 | OFF | [−6, −6] | [2, 2] | [2, 2] |
| 5 | ON | [−180, 14] | [−3, 191] | [−3, 8] |
| 6 | OFF | [29, 29] | [1, 1] | [16, 16] |
| 7 | ON | [11, 11] | [1, 1] | [−3, −3] |
| 8 | OFF | [10, 10] | [2, 2] | [0, 0] |

| Pairs used for the mean | n | C interval | H interval | K interval |
|---|---:|---:|---:|---:|
| All retained, overall | 8 | [−93/8, 51/4] | [1/4, 197/8] | [15/8, 13/4] |
| All retained, ON-first | 4 | [−179/4, 4] | [−1/4, 97/2] | [−3/4, 2] |
| All retained, OFF-first | 4 | [43/2, 43/2] | [3/4, 3/4] | [9/2, 9/2] |
| Complete contracts, overall | 7 | [87/7, 88/7] | [5/7, 6/7] | [18/7, 18/7] |
| Complete contracts, ON-first | 3 | [1/3, 2/3] | [2/3, 1] | [0, 0] |
| Complete contracts, OFF-first | 4 | [43/2, 43/2] | [3/4, 3/4] | [9/2, 9/2] |

Integer-offset enumeration at each membership change and its preceding tick gave the same endpoints. Adding the named CRC wrappers gave the same counts. There were zero phase-edge events on these particular windows. Order groups are descriptive. Pairs 1 and 4 had different background-consumer fingerprints within pair. The two unscored qualifications never enter a paired mean. [Independent constructor](gemini/constructor.py) · [Endpoint replay](reconcile.py).

## Why pair 5 limits the answer

Recovered ON p05-1 has 272 retained events, 194 certainly inside compute. Of those 194, 183 admit C or H and 11 admit all three classes. The unqualified ntdll image accounts for 180 compute events. Two raw worker image records match the local binary's size, PE timestamp and checksum. A supplementary read of all four original components, the interrupted export and the reconstructed merge found zero CodeView records for this instance. The same reader recovered both expected target-base PDB records in the positive qualification trace. Merge and component observations overlap. Current binary identity and evidence from other runs cannot establish the missing capture-time GUID and age. The one unresolved compute sample among the seven complete pairs belongs to p02-1, at an unqualified libffi-8 user address. [Component-level image check](../../coordination/WP-0061/capture-image-audit.json).

The original export timed out. Its missing final collector counters leave the number of unrecorded events unbounded. These intervals cover only retained events. Both WP-0060 confirmatory decisions remain incomplete. Its recovered mean blocking contrast was [−0.466850,+0.793425] ms and the descriptive elapsed contrast was +20.8365125 ms (upper tail 2/70).

## Which explanations survive?

More CRC samples can reflect more worker residence in CRC, a different sampling phase relative to the computation, or both. Recorder work can occur immediately after an interrupt or on another thread. For example, sample at times 0, 1, 2 and 3 ms during four milliseconds of running. One history spends four milliseconds in CRC. A second spends the first 0.1 ms of each millisecond in CRC and the remainder elsewhere. They agree at every sampled instant and on total running yet give 4.0 and 0.4 ms of CRC residence. Equal checksums and call counts constrain completed work. They do not bound the intersample processing rate.

For a fixed set of execution times A, a periodic grid of period h with an independent uniform starting phase V and complete delivery has expected sampled residence E[h Σₖ 1{V+kh ∈ A}] = |A|. Integrating V over one period partitions the real line into intervals of length h, proving the identity. The present observations establish a nominal interval of 1 ms. They supply neither an independent sampling phase nor an unaffected path or a deterministic residence-time error bound. Multiplying 12.43–12.57 by 1 ms would overstate the evidence.

Neon observed that the four OFF-first pairs account for +86 of the +87 to +88 retained CRC-count excess in the seven complete pairs. The three complete ON-first pairs account for +1 to +2. This concentration motivates checking order and prior workload. It cannot identify a cause in these eight pairs. In the six runs singled out by Neon for a single observed compute-2 CPU, the original scheduler records give compute-1 minus compute-2 running times from +9.3462 to +29.0886 ms (mean +15.8840 ms). These are scheduler measurements. Sampling a thread on one CPU does not prove continuous affinity. A future pinned-core comparison with cycles, retired instructions and reference clocks would also need to establish which thread, privilege mode and code region the counters cover. Unscoped counters and a cooldown alone cannot separate CRC, interrupt and recorder work. [Original scheduler endpoints](../WP-0060/evidence/endpoints.json.gz).

Before any further timed study, the smallest prerequisite is to demonstrate that original components and timestamped collector counters survive an export timeout, including the blind interval after the last snapshot. To distinguish phase sensitivity from extra CRC residence, a subsequent design would need controlled variation of sampling phase relative to equal work, verified delivery and an independent residence or execution-rate witness. Persistence of a time excess across phase shifts under a validated measurement model would favor the residence explanation. Sensitivity to phase while independent time stays fixed would favor aliasing. Both mechanisms can coexist. The archive gives no OCR speed estimate.

## Offline replay

From the repository root, run **python -I -B docs/research/WP-0061/reconcile.py** with Python 3.12. It checks every public event class under each definition, all window bounds and the eight- and seven-pair order summaries. Run **python -I -B docs/research/WP-0061/counts.py** for the chair's full table. The independent constructor also accepts a JSON object with the ranges and list of projected runs. Copy each run's original recorder eligibility into its complete_counters field from complete_prior. Its mathematical replay uses chair-supplied event and image projections. [Reconciliation receipt](../../coordination/WP-0061/constructor-match.json).
