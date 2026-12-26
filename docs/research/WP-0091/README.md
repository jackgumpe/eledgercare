# Does the 58 MiB increase follow a stream or a graph?

On Linux [WP-0090](../WP-0090/findings.md) saved 11.58% on the dense request, but peak reservation rose by 58 MiB for each set of twelve graphs. Its counters ended inside inference, before disposal. Flat peak tensor use could hide rising live allocations below that peak. The question is which storage still exists at the next request, and whether a change to stream or graph lifetime stops growth. A request here means one three-page OCR call on a loaded model.

## Controls and mechanism

The [accepted short and dense cases](../WP-0090/README.md) are synthetic register pages 25–27 (210 steps) and 4–6 (2,878 steps), each with 827 prompt IDs. Keep its definitions, reference files, induction on the growing key history and fixed router function at `15984bc9c444226edf8f6dee8cb8c3055d440dbd`. The output of layer l, for l from 0 through 11, remains the pair of FP32 tensors of shape (1,1,128) from the original projection. Each replay copies the current BF16 hidden state (1,1,1280) and cosine and sine coordinates (1,1,128) to fixed buffers. It clones both outputs on the original stream before the next overwrite. This keeps appends and every subsequent score independent of reuse of the graph's storage. Changing the input layout, routing object, weights or stream ordering invalidates the argument. [Offline checks](check.py) compare the projection implementation itself against WP-0089.

Use fresh workers sequentially, one model and allocator per policy. The [schedule](experiment.py) assigns 46 slots per worker. Each receives one stock warm-up, two eager short calls, 40 consecutive short replay calls, one eager short call, then a separate two-call diagnostic. Eager uses the retained summary reuse and ordered Entmax path. All requests start with new prompt, history and summary state. No cache flush, garbage collection intervention, host tuning or memory pool sharing.

| Policy | Side stream used for capture | When a set of twelve graphs is disposed | Main sets built |
| --- | --- | --- | ---: |
| F | Request a stream for every set | After every request | 40 |
| S | Request a single stream for the worker | After every request | 40 |
| P | Request a single stream for the main series | After request 40 | 1 |

This adopts [Astra's recurrence contrast](../../agent-reports/eld-rd-carbon/WP-0091/001_2026-12-26_research_eld-rd-carbon.md). I put eager checks outside the 40 calls so that the same graph set in P serves an uninterrupted run and the ordinary path always starts without graphs. The final P release is measured separately inside call 40. This omits an eager check against a resident set. Each policy must return 100,800 main query and key pairs. The P count per layer progresses by 210 to 8,400. A first visit acquires and copies actual inputs, warms three times, captures, launches once for setup, then replays for the requested result. Setup launches never increment returned counts. The producer and side streams are drained before handoff. Graph reset and reference release follow a drain. The private binding is restored on exceptions, including a failed first acquisition.

[PyTorch documents private pools for graph capture](https://docs.pytorch.org/docs/stable/notes/cuda.html#graph-memory-management). The installed Torch 2.13.0+cu130 header `include/c10/cuda/CUDAStream.h` (SHA256 `ce5d36e98bd463f9edde9a25877bcaf4a1a1c1ed6d327488da42c424cbbc197b`) describes round-robin selection from 32 default-priority streams. Other consumers can use the same pool. We count distinct native handles as observed within each worker, never equate Python constructor calls with distinct streams, and do not assume recurrence.

## Which bytes remain?

For each call take drained allocator snapshots at entry, inside the binding after inference, immediately after any disposal, and once the complete request has returned. The stock warm-up has entry and exit only. Counters reset at the start of native inference. Keep its peak record too. Current values refer to the instant of the sample. In P inspect resident requests 1–39 and both sides of release in 40. No allocation history recording is enabled.

[The collector](allocator.py) replaces native handle and pool identifiers with worker-local integer labels. Label zero denotes the original stream or the ordinary pool respectively. Associate the live graph pool IDs reported by each graph with segments. Per cell record stream, pool, allocated bytes A, pending free bytes Q, inactive bytes I in segments with active bytes, wholly idle segment bytes H and segment count. For a segment of size R with active bytes V, use Q = V − A. Put R − V into I when V is positive and into H otherwise. Thus A + Q = V and A + Q + I + H = R by substitution. The same identities must hold after summing across the disjoint cells. Compare with independent allocator totals. Counters below are bytes with 1 MiB = 1,048,576 bytes.

For a 20 MiB segment with 9 allocated and 12 active, plus one 20 MiB idle segment, the four categories are 9, 3, 8 and 20 MiB. Calling all 31 unallocated MiB immediately releasable would count pending use and holes in an active segment. An idle segment tagged with a capture pool does not prove the graph is alive. Also count weak references still alive among the twelve graph objects, 36 input buffers and 24 output tensors after the request. A zero count excludes those Python objects only. Other tensors or library workspaces can still hold storage. Omitted from the archive are device addresses, model data and raw snapshots.

## Frozen decision

For main call j in 1…40 let dⱼ be current reservation at exit minus entry. Let Uⱼ count distinct capture stream labels seen through j, and Bⱼ count graph sets captured through j. The ideal additive model in F and S is

```text
Tⱼ = sum(dᵢ, i=1…j) = h Uⱼ + b Bⱼ
dⱼ = h (Uⱼ − Uⱼ₋₁) + b,   U₀ = B₀ = 0.
```

Here h and b are fixed bytes per previously unseen stream and per capture set. Both policies acquire one set per call, so successive subtraction proves the second line. In P, where neither count increases after first use, test for zero further change separately. The initial P offset may differ. Growth on final release, or a decrease there, fails exact flatness and must be distinguished from drift while resident.

The [reader](report.py) requires all of the following before attributing an exact pattern.

1. Within each worker check the second eager and trailing eager reservation deltas, all gaps from the first eager exit through the trailing eager entry, the allocation retry counts across those calls and surviving tracked objects after disposal. If any are nonzero report a control change. Report the first eager delta as warm-up history.
2. Require an observed repeated F handle. If none, recurrence remains untested. Require all P reservation changes after the first to be zero. Report any deviation.
3. Pool F and S increments by first occurrence or recurrence within each worker. Require exact equality within each group. Call the two values a and b respectively. Then h = a − b. Positive a and zero b match a distinct-stream effect alone. Equal positive a and b match a capture effect alone. If a > b > 0 both contribute. Other or nonuniform results remain descriptive. This is an exact signature, not a statistical fit or a mechanism proof.

For 32 distinct F streams, h = 58 and b = 0 MiB predicts 1,856 MiB in F and 58 MiB in S. With h = 34 and b = 24, the same earlier eight increments predict 2,048 MiB in F and 994 MiB in S. Repeated positive increments falsify the first model. The snapshot partition tests where the changes appear. An exit plateau on these requests cannot establish bounded use on all future inputs. Timing from render to durable output includes live and release snapshots. With one worker per policy and fixed order it serves only as context.

## Correctness and return

After main disposal and the trailing eager call, each worker captures a separate set from a dense request and reuses it on a short one. Compare all 37,056 published query and key pairs per worker with fresh native bytes. Recheck 37,044 after their next overwrite, including the transition. Require matching per-layer digests against the earlier short-first diagnostic. The final twelve pairs have no next visit. Main calls retain exact stock IDs, text, witness, binding, counters, history, stop and parser checks without reading back every intermediate tensor.

No missing, failed, retried, mismatched or unverified call qualifies. The [assignment](../../coordination/WP-0091/assignment.md) and [limits](../../coordination/WP-0091/plan.md) apply throughout one locked series. Verify observed ownership, zero compute between workers, serial process retirement, unchanged installation, inputs and weights, and lock return. No inference on attention or production release.

From the repository root run `python3 -I -B docs/research/WP-0091/check.py` with CPython 3.12. After execution run `python3 -I -B docs/research/WP-0091/report.py --brief` to verify the sealed series offline.
