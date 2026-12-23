# Can a six-ID schedule shorten a three-page Linux OCR request?

The [reviewed schedule and proof](../WP-0079/proposal.md#what-can-a-single-token-route-preserve), [qualification after review](../WP-0079/findings.md#what-would-a-miss-mean) and [independent design](../../agent-reports/eld-rd-carbon/WP-0081/001_2026-12-23_research_eld-rd-carbon.md) apply in full. We predict earlier completion on [one synthetic inspection window](../../coordination/WP-0081/rasters.json) with a positive median saving during decode. We test that prediction directly because [the seven wins on one order](../WP-0080/findings.md) may depend on that page. Apply the exact WP-0080 algorithm and inference rule at `c0289c565632998b6f4640795da7619a4cc2258d`. The separate [scale checkpoint](scale-checkpoint.md) follows priority five.

## The only difference in the comparison

[Native A](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L750-L824) forms a row of 64 counts, copies it to the host after sorting and packing, and scans the counts. [B](../WP-0080/dispatch.py) omits the table, copies the six existing int64 IDs at that point and sorts them on the host. Require six distinct indices in 0 through 63. A nonzero count is then one, so both enumerate the same selected set in ascending order. The device permutation still selects row zero for every call and restores every result to its original weight slot. For example, IDs beginning (7,1) with four larger IDs call expert 1 first, restore its result to slot 1 and weight it there. Duplicate IDs or two input rows break the argument. Reject invalid visits. Leave the multi-row prefill native and refuse unsupported configurations.

Both arms use the same per-instance request wrapper, [full-refresh summaries](../WP-0074/reuse.py), [ordered Entmax](../WP-0077/isolate.py), observer and normal generation. Entry checks and exit restoration are charged. The candidate's ID validation and sort count against B. Only the private worker binds methods, and only for the current request. No extra timing within layers.

## What grows in this replication?

Each of three pages contributes one marker and 273 image positions to five fixed positions. The [prompt](../WP-0077/inputs.py) has 827 positions. The expected 210 generated IDs include markers at zero-based indices 0, 71 and 209. Page three is blank. At emitted index $j$ the decoder processes position $827+j$ before making its next choice. Stop follows the final marker. Both arms have native prefill on 827 rows, then $11 \\times 210=2{,}310$ single-row expert schedules, 13,860 selected expert calls and $12 \\times 210=2{,}520$ attention visits. Pass the lengths explicitly to the unchanged dispatch and diagnostic code.

The first build at 827 and the seven multiples of 32 from 832 through 1,024 give eight builds per layer. Allowable image blocks change from 0–8 to 8–17 at 898 and to 17–25 at 1,036, both between builds. The diagnostic checks these live masks before the distance filter. A mask cached until the next build would already be stale at 898. The longer input has fewer output steps than the 222 on the one-page order. Content and the n-gram window change too, so the two timing results cannot isolate a length effect.

## Gates and measurements

[The worker](page_worker.py) first uses one excluded stock A.pdf warm-up and the existing cutoff and weighting fixtures. G and H are excluded diagnostic A and B requests, using [router parity](../WP-0077/comparison.py) and [expert parity](../WP-0080/probe.py). The latter observes actual tensor CPU calls and guards against explicit scalar reads in dispatch. This is a Python-level count of logical transfers, with no estimate of bus activity or wait duration. Diagnostic snapshots occur outside that observation. Require exact tensor bytes and layout, expert order and packed storage relationships, including the routed sum, shared output and layer result. Keep only receipts after comparison. Every three-page request must reproduce the [archived output](../WP-0074/evidence/output-5.json) including text, token stream, source references, stop and protected path. A changed weight, fallback, error, timeout or missing attempt stops the run without ranking. No retries.

After both gates pass, exclude one warm inspection window in each arm (a, b), then run AB, BA, BA, AB twice. Measure integer nanoseconds from before rendering and request installation through output writes, cleanup and final synchronization. Common clocks at token choices partition each complete duration into time before first choice, from first choice to stop, and after stop. Checks of receipts and writing timing metadata follow the clock. Use all 16 measured requests.

For pair saving $d=A-B$ report $100d/A$. For AB and BA savings $x,y$ in each block let $q=(x+y)/2$ and $r=(x-y)/2$. For constant additive drift $b$ per slot and saving $s$, $x=s-b,y=s+b$, giving $q=s$. Carryover or irregular shifts can persist. Let $m$ be the midpoint median of the four $q$ values. Require at least seven wins, at most one nonwin per order, all $q>0$ and

$$m>2\max(\mathrm{median}|q-m|,\mathrm{median}|r|).$$

Even eight wins with $(x,y)=(6,2)$ ms fail at equality. Reverse signs for slowdown, otherwise mark unresolved. A request pass needs a positive median decode block saving to support the joint prediction. That sign alone cannot attribute the full effect. Report the other phases and every pair. Retain native dispatch on a miss. No alternative automatically advances. No confidence bound, accuracy or other-length inference.

## Reproduction

Run `python3 -I -B docs/research/WP-0081/check.py` offline. The chair also uses `--torch-cpu` in the pinned, device-hidden environment with deterministic stand-in arithmetic and native inference code. After evidence publication run `python3 -I -B docs/research/WP-0081/report.py` to reconstruct the result. The [assignment](../../coordination/WP-0081/assignment.md) and [lease plan](../../coordination/WP-0081/plan.md) constrain the one live comparison.
