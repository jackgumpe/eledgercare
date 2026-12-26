# Why did each fresh set of router graphs add 58 MiB?

**We measured two separate costs.** On this machine a previously unseen capture stream added **34 MiB** to ordinary allocator storage. Each new set of twelve graphs added **24 MiB** in graph-specific pools, even when the stream was reused. Keeping the same graphs across 40 calls held the total increase to **58 MiB**, all on the first call.

The [dense study](../WP-0090/findings.md) had seen eight 58 MiB rises with stable peak tensor use. It could not tell how much memory was active after disposal or what would happen when a stream returned. Here we deliberately changed stream and graph lifetimes in three serial, fresh Linux workers. Each started the comparison at 7,134 MiB reserved and read the same synthetic register pages 25–27 with 210 decode steps per call.

![The original policy grew by 2,048 MiB. Reusing one stream grew by 994 MiB. Reusing one graph set held at 58 MiB above baseline.](allocator.svg)

[Every request](measurements.md) · [Frozen rules](README.md) · [Primary summary](../../coordination/WP-0091/summary.json) · [Two offline reconstructions](reproduction.md)

## Which policy stops the growth?

| Main policy | Distinct streams | Sets created | Ordinary increase | Graph pool increase | Reserved at exit 40 | Total increase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F · Request a stream and capture each time | 32 | 40 | 1,088 MiB | 960 MiB | 9,182 MiB | **2,048 MiB** |
| S · Hold one stream and capture each time | 1 | 40 | 34 MiB | 960 MiB | 8,128 MiB | **994 MiB** |
| P · Retain one set of graphs | 1 | 1 | 34 MiB | 24 MiB | 7,192 MiB | **58 MiB** |

The denominator is the growth over 40 short requests, including final disposal. P avoided 1,990 of the 2,048 additional MiB in F (97.17%). Measured against F’s total reservation at exit, that same difference is 21.67%. The later dense-first diagnostics are separate.

[Request 32](evidence/memory-34.json) completed the first pass through 32 handles. [Request 33](evidence/trace-35.json) returned to the first stream. Its [entry and exit](evidence/memory-35.json) were 8,990 and 9,014 MiB. Each of the final eight F calls added exactly 24 MiB. S showed the same 24 MiB change on all 39 recaptures after its first call. P showed **zero additional reservation on calls 2–40**, including disposal. Reusing a stream removed only one of the two costs.

[Astra](../../agent-reports/eld-rd-carbon/WP-0091/001_2026-12-26_research_eld-rd-carbon.md) proposed two explanations consistent with the short history. Let U count distinct capture handles so far in a process and B count sets created. For the cumulative change T in MiB the observations satisfy

```text
T = 34 U + 24 B.
```

On a repeated handle with fresh graphs, U is unchanged and B rises by one. This fixes the per-set term at 24. A first use raises both counts by one, giving a per-handle term of 58 − 24 = 34. F therefore ended at 34 × 32 + 24 × 40 = 2,048 MiB above baseline. A stream-only explanation predicted 1,856 MiB and no increase on repeated handles. S would then have grown by just 58 MiB. Both predictions failed.

This exact fit describes this run. It also agrees with the allocator labels, independently of the arithmetic on total reservation. Every main call had twelve matching live pool labels. No other pool contributed to the increases. The nine eager controls and all 126 gaps between the opening eager call and trailing eager call across the three workers showed zero change in reservation. The main comparisons had no allocation retries or surviving tracked objects after disposal.

## What stayed in memory?

[PyTorch distinguishes memory in use by tensors from memory reserved by the caching allocator](https://docs.pytorch.org/docs/stable/notes/cuda.html#memory-management). We took synchronized snapshots at entry, with the graphs live, just after disposal where applicable, and after the entire request scope ended. The [cell reconstruction](reproduction.md#locate-each-change) sums each segment once and reconciles allocated, active and reserved bytes. The following observations cover all 126 graph calls, including the six diagnostics.

* **The ordinary capture stream** showed two segments totaling 34 MiB. With the graphs live, 33,597,440 bytes were allocated there. The aggregate counters do not identify the operations that requested those individual blocks.
* **Each of the twelve graph pools** showed one 2 MiB segment with 1,024 bytes allocated at the live observation. The two FP32 outputs per layer contain 2 × 128 × 4 = 1,024 bytes, consistent with this amount. The sample is taken after inference. Temporary operations during replay may need more space.
* **At all 84 disposals**, those ordinary side-stream segments and twelve matching pool segments were wholly idle. Previously captured pools retained their reservation in this series. These observations do not measure what the allocator would release under pressure.

Call 40 in P makes the distinction concrete. [Slot 134](evidence/memory-134.json) showed 6,535.836 MiB allocated at entry and 6,503.772 MiB after return. All 72 tracked graph objects and buffers were alive at the end of call 39, and none remained alive after 40. Reservation stayed at 7,192 MiB throughout. Retaining the graphs deliberately kept about 32.064 MiB allocated between requests. We found no accumulating live references among those objects. We cannot rule out other lifetimes or infer a permanent leak from the idle segments.

## Did the graphs read the right inputs?

All **138 slots** passed without retry. These comprised three stock warm-ups, nine eager controls, 120 main replay calls and six diagnostic calls. All 135 three-page outputs were byte-identical to their stock references, including IDs, stop, parser and witness. P replayed 8,400 times per layer on the main sequence. History and summaries started fresh on every request.

Each worker then captured a **separate** set on dense pages 4–6 (2,878 steps) and reused it on the short input (210 steps). Across the workers, 111,168 query and key pairs matched eager bytes and 111,132 prior results survived the next overwrite, including each input change. All per-layer digests matched [WP-0090's opposite order](../WP-0090/README.md). The last twelve pairs per worker had no subsequent overwrite. The main sequence used end-to-end checks without per-visit byte comparisons. These diagnostics verify a change of input on a new set. They do not test one persistent set across the entire 48-page register.

## Decision and next experiment

[Opus](../../agent-reports/eld-owner-probe/WP-0091/002_2026-12-26_review_eld-owner-probe.md) requested confirmation of the installed snapshot interface. [CPU inspection](../../coordination/WP-0091/cpu-checks.json) confirmed the keyword and stream descriptor before admission, and the live run reconciled every sample. Opus also pointed out that driver allocations are outside the Torch counters. The largest sampled process totals in F, S and P were 9,562, 8,508 and 7,606 MiB respectively across the full workers. The samples are periodic and can miss brief peaks.

[Neon independently accepted the reconstruction](../../agent-reports/eld-math-reviewer/WP-0091/003_2026-12-26_review_eld-math-reviewer.md) at `a1532c428a21c4723332c983ecc46da926548d42`. The reviewer checked the first recurring handle, final P disposal and all three dense-first transitions. Those excluded diagnostic captures gave another useful check. [F](evidence/memory-44.json) and [S](evidence/memory-90.json) each added 24 MiB on a previously observed handle. [P](evidence/memory-136.json) added 58 MiB when it built a new set on a new handle after the 40-call experiment. Keeping the original set and replacing it are materially different operations.

**Keep one set of twelve router graphs per compatible loaded worker in the next Linux research comparison.** Bind it to the same router objects, weights, layout and stream ordering. Keep histories, summaries and output ownership per request. A model change or incompatible layout invalidates that set. This recommendation assumes one request at a time. Sharing the same mutable input buffers across concurrent requests would break the argument.

I recommend comparing the retained set against the eager Linux path over the [same 48-page register as WP-0086](../WP-0086/findings.md). Use one graph set through sixteen successive three-page requests, preserving fifteen history resets. Include setup and disposal in whole-document elapsed time and inspect synchronized reservation after each window. Repeat with counterbalanced eager pairs and eager repeats. Incorrect joined output, growth associated with further captures, or a saving within repeat variation would each challenge adoption. Keep attention outside capture until this comparison isolates the router's contribution.

With one process per policy, fixed order and memory snapshots inside the clock, these data cannot establish whether retaining a set improves latency or preserves the earlier speed advantage.

The supervised series lasted 1,736.392 seconds on the monotonic clock. [Frozen source](README.md) `ca962d9eb3293e688952b52c4ae0124b4c342772` · [Sole release](../../coordination/WP-0091/release.json) `f6e0e4923a906631e086160b87527c5dd9477f63` · [988 sealed records](../../coordination/WP-0091/checks.json) `63ed78149d81387caa8f8f7eb4e5d544124f1388`. [All three workers exited and the lock was returned](evidence/return.json). No wider capture, host scheduling or product change was released.
