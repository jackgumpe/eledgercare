# Does the guarded graph finish three main projections sooner?

In [WP-0093](../WP-0093/findings.md), adding graph replay to the main attention projections won four of eight three-page comparisons. The first step lost a median 7.039 ms. Later savings changed sign with the estimator. A small local saving could have disappeared in whole-request variation. Alternatively, recurring checks, copying and publication could exhaust the saving from fewer host submissions. This experiment distinguishes these explanations for the **isolated** operation on one Linux worker and ordered input sequence.

[Design challenge from Astra](../../agent-reports/eld-rd-carbon/WP-0094/001_2026-12-26_research_eld-rd-carbon.md) at `6fc24e0a5c6bdc77338077c21002417b08074e55`. The [projection and history equations](../WP-0093/README.md#dependency-boundary), [memory accounting](../WP-0091/README.md) and [local timing model](../WP-0089/README.md#through-the-next-operation) apply at repository base `35ae2b0f09961778fd892df1968a32a9ac7b8deb`. Here the observations are complete sweeps of projections without the next operation. There is no second document pass or timing claim for OCR.

## Same inputs and same recurring work

Take one stock warm-up. On pages 25–27 of the synthetic register collect one prefill of 827 IDs and 210 decode steps using completed summaries, ordered Entmax and the existing router replay. Each of twelve layers sees one hidden state per step. Let j range from 0 to 209, ℓ from 0 to 11 and i = 12j + ℓ. Index i runs from 0 to 2,519. At the three [native call sites](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L484-L510) save independent device copies of the BF16 hidden row Hᵢ and its native outputs Qᵢ, Kᵢ, Vᵢ before reshaping. Each has shape (1,1,1280). Pass the originals onward. Check the stock output, prompt, observer, raw page coordinates, cache appends and all twelve mixed digests against the [previous eager main diagnostic](../WP-0093/evidence/trace-35.json). Check router identity and bytes separately. Retire that router set after collection and reuse its side stream. Neither arm of the isolated comparison executes the router.

For x a single row and Wℓ,p the fixed 1280 × 1280 BF16 weight of linear module p in layer ℓ, with output index first, define

```text
Fℓ(x) = (x Wℓ,Qᵀ, x Wℓ,Kᵀ, x Wℓ,Vᵀ)
Aᵢ    = Fℓ(Hᵢ) via three inline module calls
Bᵢ    = copy Hᵢ to Xℓ, replay (Uℓ,Q, Uℓ,K, Uℓ,V) ← Fℓ(Xℓ),
        return (clone Uℓ,Q, clone Uℓ,K, clone Uℓ,V)
```

This notation denotes the installed kernels in their original order. The mathematical functions, 36 checkpoint weights, precision, layer objects and layouts stay fixed. The [single loop](sweeps.py) uses the same ordered (layer, H) tuple in both arms. As Astra emphasized, an extra 1 µs per visit on A could exaggerate savings by 2.52 ms per sweep. A calls each module inline. B uses the original [WP-0093 project function](../WP-0093/attention.py#L212-L234) and [Graph.run](../WP-0093/attention.py#L75-L82). We bind its code object with the active, resident, non-diagnostic settings. A positive prior counts the constructor's setup launch and completed runs. The closure counter starts at zero each sweep. This preserves layer, step, stream, layout, copy and publication work on every visit. The same hidden rows already exist for either alternative. Building a measurement closure, auditing counts and collecting inputs are outside the clocks. For scored sweeps drop each returned triple at the end of its visit. Views, attention and the growing history are absent. Their interleaving, dispatch and overlap could change the result in real decode.

## What guards against a stale publication?

Each graph is captured on the drained side stream from the first row for that layer using the [prior implementation](../WP-0093/attention.py). With serial execution, a stable module and matching input layout, a stream-ordered copy makes Xℓ equal to Hᵢ before replay. Assuming deterministic capture-safe native kernels, the three maps produce the same result as A. Their clones complete before any later overwrite on that stream. By induction over i, reuse preserves each earlier publication. Concurrent writes or output views would invalidate the argument. This is a conditional proof. The byte tests address this particular set of device operations and inputs.

For example, a borrowed output that reads 5 at the end of the first sweep may change to 3 and later return to 5. Checking only final values could miss that error. Before scoring, run A, B and B again. Hold the **actual** returned tensors through later writes, compare every triple to the collected native outputs including signed zeros, and compare the final B1 triple of each layer after the first and second sets of twelve B2 writes. The first two stored rows differ in every column at every layer. Recheck all of B1 after B2. Require distinct storage across 4 × 2,520 collected tensors, 4 × 12 static buffers and 9 × 2,520 published tensors, giving 32,808 allocations checked by storage address. Store counts only. The saved rows contain 25,804,800 logical bytes. Hash their ordered columns per layer before and after local work. Only transient hash input leaves the device. No tensor files or pointer values are published.

Release diagnostic outputs before timing. During measurement observe zero graph call increments for A and 210 per layer for B. With two validation B sweeps and eight scored B sweeps the final count must be 2,100 per layer, excluding setup. No diagnostic byte reads in the timed loop. Record synchronized memory snapshots, pool labels, zero allocation retries, and 60 live graph objects, buffers and outputs dropping to zero after disposal. Reservations may outlive objects.

## Completion decides

For each sweep synchronize, record the start a on the host monotonic clock in nanoseconds, execute all visits without intermediate barriers, record b after submission, synchronize and record c. Host issue I = b − a can include runtime waits. Drain D = c − b includes synchronization overhead. Completion T = c − a = I + D. These are wall times. For example, if A issues in 100 ms and drains in 1 while B issues in 94 and drains in 8, B issues 6 ms sooner but completes 1 ms later. The [offline checks](check.py) require this reversal to be detected.

Use [32 fixed sweeps](experiment.py), with spaces separating pairs and vertical bars separating rounds.

```text
AB AA | BA AA | BA AA | AA AB | AA AB | AA BA | AA BA | AB AA
```

For I and T separately, d = A − B, reduction = 100d/A percent. Give each AA repeat pair the labels of the treatment pair in the same round. For neighboring rounds with opposite orders write u for the AB saving and v for the BA saving. Then q = (u + v)/2 cancels a constant additive order effect and r = (u − v)/2 retains it. Nonlinear drift can remain. With m the median of the four q, require seven or more wins, at least three in each order, four positive q and

```text
m > 2 × max(median |q − m|, median |r|).
```

Mirror this test for losses. Withhold direction if the AA controls qualify in either direction or |m| fails to exceed the largest two-round mean of absolute AA differences. Record drain descriptively. Require faster completion, positive total completion savings and positive total savings against the immediately preceding A for a local win. Report first following A minus second following A to expose carryover. Incomplete attempts, mismatches, unverified return or breached guards withhold the result. This screen makes no population significance claim. Visits are dependent and never independent trials.

Charge C nanoseconds for acquisition of the twelve main graphs including warm-ups, first launches and synchronization plus drained disposal. The pre-existing stream is shared with the router. The saved sample and validation passes are research overhead. With additive costs and identical workload, the observed eight-sweep balance is Σd − C on T. For a constant saving d over n sweeps, nd − C follows by summation. If d = 2 ms and C = 7 ms, four sweeps are needed for a positive balance. If d ≤ 0 no positive C can be recovered. This arithmetic cannot establish the value of retaining graphs across documents.

A local win merits considering a later check with dependent operations, subject to the planned CPU placement comparison. Failure to establish a local gain parks this three-projection change. Keep the accepted router path either way.

## Reproduction and custody

[Assignment](../../coordination/WP-0094/assignment.md) · [limits](../../coordination/WP-0094/plan.md) · [supervisor](page_lease.py) · [worker](page_worker.py) · [reader](report.py). From the repository root run `python3 -I -B docs/research/WP-0094/check.py`. With the pinned isolated environment and CUDA hidden, add `--torch-cpu --render` for the BF16 stand-ins and raster checks. Once sealed, `python3 -I -B docs/research/WP-0094/report.py --brief` verifies the receipts. Only the coordinator may release one series after independent source acceptance and device admission. No CPU, production or model change.
