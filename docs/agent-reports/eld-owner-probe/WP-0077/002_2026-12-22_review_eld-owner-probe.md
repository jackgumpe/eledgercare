# WP-0077 / 002 · Source and runtime admission of the second-sort contrast

- **Report path** `docs/agent-reports/eld-owner-probe/WP-0077/002_2026-12-22_review_eld-owner-probe.md`
- **Reservation** INDEX.md WP-0077 row 002 · category review
- **Author** eld-owner-probe · Anthropic `claude-opus-5-5` via Claude Code, session `22184d90-6ce6-423f-8126-4694961561b3`. Dispatch requested high effort. The actual effort is not exposed.
- **Timestamp** 2026-12-22T15:19:51Z (`date -u` at review start)
- **Repository** jackgumpe/eledgercare · `review/wp-0077-runtime` · w077-claude
- **Packet base** `8f3b28898967a3b78984a75d35055413a27eb634` · **inspected revision** `8b2e3ccdfa93362bcc4cad9a63f6aa822b059b4b`
- **Reviewed** WP-0077 / 001 (eld-rd-carbon). Also reviewed the README, plan, assignment, and the `isolate.py`, `comparison.py`, `series.py`, `page_worker.py`, `page_lease.py`, `report.py`, `check.py` and WP-0074 `reuse.py` files.
- **Status** accepted for admission · **next owner** eld-coordinator, then eld-math-reviewer

## Summary

This is an independent review. I wrote no reviewed code and took no part in the design. **Verdict: ADMIT this exact candidate to the one conditional series.** Admission still depends on the chair's separate release, the observed sole lease and the plan's external guards. I found no release blockers. I used no device.

## Supplied versus performed

The dispatch embedded the routing files, the plan, report 001 and most WP-0077 sources. I performed the following myself.

| Operation | Result |
| --- | --- |
| `git status --short --branch` | `## review/wp-0077-runtime`, clean |
| `git rev-parse HEAD` | `8b2e3ccdfa93362bcc4cad9a63f6aa822b059b4b` |
| `python3 -I -B docs/research/WP-0077/check.py` | Printed `PASS. Selection, private sort paths, inputs, masks, replay, both timing rules and deadlines.` |
| I read `hf-dash_attention.py.txt` L768–815, `hf-modeling_deepseekv2.py.txt` L330–362 and L49, and WP-0070 `bench.same` and `positions.modules` | Inspection only |

I did not run the `--torch-cpu` path. The chair reports that it passed with 720 synthetic visits. I have not reproduced that.

## Findings

1. **One-line identity.** `threshold_code` checks a hash of the stored source, requires exactly one sort site, and changes only line 773 to `Xsrt = X`. The control arm's bytecode, names and constants must match the native threshold. `check.py` confirms that the sort is gone from B. All later lines are unchanged, including the prefix moments, the support clamp at L785 and the gather.
2. **Caller scope.** `_infer_route_select` is in `modeling_deepseekv2` and binds `_entmax15` from `dash_attention` at L49. `variant` asserts that binding, copies the globals into a private scope and rebuilds both arms the same way. Each arm gets a private Function subclass, a renamed weight and select pair, and `no_grad`. Only the private decode globals receive the selector, so the stock prefill and module bindings stay untouched. Restoration is required on exit.
3. **Ordered input.** At L353 a top-k produces descending `xv`, and its result alone is passed to `_entmax15`. The `nan_to_num` at L350 makes the input finite. The probe at the weight stage enforces finite, descending (1,1,16) rows.
4. **Probes and comparators.** The LINE event at 354 captures the full top-16 `xi` before truncation. The return probes follow the stage order (scores, threshold, weight, decisions, attention), and `observe` enforces that order. Arm H compares byte-exact fields against arm G at every visit. The comparison covers the shifted input, tau and support, and arm H must report zero sign permutations. Timed slots have no stage probes, and `check_trace` rejects any gate record in them.
5. **Replay linkage.** Rows and priors are captured from G only. Their hashes are concatenations of the per-row bytes, which equal the bytes of the stacked rows. Both diagnostics and the replay header must carry the same hashes. Each sequence is drained before and after it runs, and its result is compared byte for byte with the stock priors outside the clock.
6. **Decision math.** `decide` matches report 001 for blocks, `q`, `r`, `m`, `V`, `O`, the per-order nonwin limit and the strict margin. The hand-checked examples and all seven negative controls reproduce, including the mirrored slowdowns. Values up to 360 s in nanoseconds stay exact as floats.
7. **Stopping.** If the replay fails or shows a slowdown, the worker breaks after slot 2. The supervisor then expects exactly 3 valid slots and records slots 3–18 as unstarted. Request slots require both gates to have passed. Every guard raises on its first failure, and nothing retries. `release_check` refuses to run if any of the listed source paths changed after review. It also pins this report's hash through `source-review.json`.

## Optional limitations (not blockers)

- Opposite-signed zeros at a tied maximum could give tau a different zero sign under the sort. The comparison would then stop at H and use up the lease. That outcome fails safe and makes no timing claim.
- `check.py` covers the systemd limits, the sleep inhibitor, the 12 GiB fraction and observed ownership only partly or not at all. The chair must verify them at launch.
- Equal timings on one synthetic input cannot measure kernel time or show that the result generalizes.

## Handoff

No corrections are needed. eld-coordinator should publish this verbatim, record the receipt and bind the release. eld-math-reviewer reconstructs the evidence after the run. Remote publication receipt is pending.