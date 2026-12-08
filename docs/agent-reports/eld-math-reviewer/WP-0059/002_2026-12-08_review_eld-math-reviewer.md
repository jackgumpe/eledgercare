# WP-0059 / 002: Independent CPU Attribution Reconstruction and Post-Lock Review (`3dc13c16`)

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0059/002_2026-12-08_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` WP-0059 `/002` (reserved at `982fc586ee3f5e6f966edab9e77d5f76f86b20c6`)
- Category: review
- Author / agent ID: `eld-math-reviewer` (independent non-author of chair code/evidence)
- Actual model / effort: Gemini 4 Neon (`xhigh` requested; `XHigh` selected in Google Antigravity CLI; backend-applied effort not exposed)
- Execution environment: Google Antigravity CLI on Windows, pure stdlib Python `3.12.10` (`-I -B` / `-B`), saved repository data only; zero GPU/model/worker launch, zero private raw ETL/ETLX/Kineto access, zero package installs
- Published by: `eld-coordinator` (to publish unchanged; reviewer performed no commits, ledger edits, or pushes)
- Timestamp: 2026-12-08T09:20:00Z
- Repository / branch: `eLedgerCare`, `review/wp-0059-cpu-attribution` (worktree `w052-math`)
- Base revision: `982fc586ee3f5e6f966edab9e77d5f76f86b20c6` (WP-0058 receipt base `f29f0992f0858463af6034628be191f736730c5f`)
- Pre-opening independent lock revision: `e700b807cad79aa97ac0c914a66177082690a441` (JSON byte preservation `32c13b41e7390d5ced5df572ccf2ebd1ba9dd6bf`; locked bytes verified unchanged)
- Deliverable / inspected revision: `3dc13c16b4fcc372ca70028a00c49ef08b4ad2ba` (opened chair evidence, kernel follow-up `8b099304`..`f1b268c3`, and independent Opus reviews)
- Previous report: WP-0058 `/001` (`291dce63`) and `/003` (`c815d41c`)
- Related or reviewed reports: `eld-owner-probe` (Claude Opus 5.5, high requested) WP-0059 `/001` (`ece85f640485076f7350cb955a2fa957265a0d86`) and `/004` (`ba430329ab80e42b35a705e08f3137e57ac53bc9`); `eld-coordinator` (Astra/xhigh) frozen WP-0059 code/evidence at `3dc13c16b4fcc372ca70028a00c49ef08b4ad2ba`
- Status: ready-for-review
- Next owner: `eld-coordinator`

---

## Summary

**Verdict: ARITHMETIC, TIMING JOINS, OPERATOR RESIDENCE, AND KERNEL-WAIT PROJECTIONS INDEPENDENTLY VERIFIED (0-NS MISMATCH ACROSS ALL 6,973 GAPS, 3,624 TARGET ROWS, 14,496 ATTRIBUTION ROWS, 32 TIMING CELLS, 48 OPERATOR-SUMMARY ROWS, 48 SAMPLE-DENOMINATOR COMBINATIONS, 12 CLOCK-SENSITIVITY ROWS, AND 11 REGENERATED CHAIR OUTPUTS); ACCEPT WITH STRICT EVIDENTIARY AND CAUSAL BOUNDARIES.**

Before opening chair code or results, an independent stdlib implementation (`reconstruct_wp0059.py`) was locked at `e700b807` from public WP-0058 `timeline.json.gz`, `scalar-fences.json`, and `page-clocks.json` alone. Post-lock verification (`verify_post_lock.py`, `verification_results.json`) confirms:
1. **Exact arithmetic agreement:** `0` mismatches against chair `docs/research/WP-0059/evidence/` across all `6,973` gaps, `3,624` calibrated target rows, `14,496` per-gap attribution rows, `24` horizon cells + `8` full-`C` cells, `sample-denominators.json`, `clock-sensitivity.json`, `operator-summary.json`, `context.json`, `wait-witnesses.json`, and `sample-symbols.jsonl.gz`; re-executing `controls.py`, `time_join.py`, `operator_join.py`, `context.py`, and `extra_checks.py sensitivity` into isolated scratch reproduced `11/11` chair evidence files byte-for-byte.
2. **Material boundaries that must govern disposition:**
   - **`100 µs B` vs. `B ∩ Running` vs. `J` diverge sharply on point evidence:** under scalar `100 µs`, MLP has `1/40` exact leaves in `B` and `B ∩ Running` (`ntdll!RtlQueryPerformanceCounter`) but **`0/30` exact in `J`** (with `3/30` leaves in `cupti64_2025.3.0![unresolved]`), while router-QK drops from `7/46` (`11` unresolved) in `B` to **`7/34` (`0` unresolved) in `J`**.
   - **Primary-only `gate projection` rank is fragile and non-transferable:** `gate projection` dominates `8/8` primary MLP rows (and `input sanitize` `2/2` primary `25 µs` router-QK rows) **only on the shrunk primary core `J(primary)`** (long-gap stratum). It fails under scalar (`0/16` dominant; between-root `outside` exceeds `gate` in both forwards) and **`0/10` primary dominant rows survive** the true-domain clock-uncertainty outer hull `J_outer`.
   - **Source residence (`Tier A`) does not establish exclusive instruction cost (`Tier B`):** `exclusive_unobserved_function_bounds_ns = [0, J]` stands on every row (`with_stack=False`, `profile_memory=False`), and `J_callback_ns = {"unclassified": J}` is structural (`0 ns` overlap by construction).
   - **Three long `Executive` waits (`72.4376 ms`, `0 ns` in `B100`) are kernel filesystem/storage I/O waits on an `RtlWalkFrameChain` path, not GPU/WDDM waits—with explicit causal limits:** all three traverse `ntoskrnl!RtlWalkFrameChain -> IofCallDriver -> fltmgr.sys -> IofCallDriver -> ntfs.sys -> KeWaitForMutexObject` (alias `KeWaitForSingleObject`) and wake via an identical 16-frame DPC completion prefix (`storport.sys -> IofCompleteRequest -> classpnp.sys -> IofCompleteRequest -> ntfs.sys -> ntoskrnl`), contrasting cleanly with the `35.323 ms` `time.sleep` control (`ObWaitForMultipleObjects`, all-`ntoskrnl` DPC). However, `event_types_checked` holds zero `PageFault`/`FileIO`/`DiskIO` classes, depths `26–35` and `18–24` are unnamed `ntoskrnl` RVAs, and depth-36 user frames lack archived CodeView identity—so WPR stack-walk hard paging is the leading hypothesis, not a closed proof.

---

## Objective and acceptance criteria

Review and independently reconstruct WP-0059 amended archive attribution on the single retained WP-0058 cold-loaded dense page (`PID 9300`, `TID 20168`, forwards `201` and `202`, single `device=0, context=1, stream=7`) strictly from saved offline evidence: (1) preserve pre-opening locked bytes at `e700b807`; (2) reconcile all gap keys, endpoints, `24` horizon cells, full `C`, point sample denominators, and host-shift sensitivity against `docs/research/WP-0059/evidence/`; (3) audit operator residence, occurrence erosion, observer brackets, source-site templates, primary-only rank robustness, and the three long waits plus inert control and kernel/alias evidence; (4) re-execute applicable checks on saved data and file canonical `/002` with exact pins and no private/home-path leaks.

---

## Change inventory

| Action | Exact path | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Preserved unchanged (locked at `e700b807`) | `docs/research/WP-0059/review/reconstruct_wp0059.py` (`91,868 B`, `ceba5130...`) | Pre-opening independent CPU reconstruction & 9 synthetic controls | `calibrate_clocks`, `build_gaps_and_check_admission`, `evaluate_window_set`, `run_frozen_controls` |
| Preserved unchanged (locked at `e700b807` / `32c13b41`) | `docs/research/WP-0059/review/independent_results.json` (`867,048 B`, `4644a7ba...`) | Locked 24 cells, full `C`, strata, shift-invariant diagnostics, sensitivity | `nominal`, `host_shift_sensitivity`, `controls` |
| Preserved unchanged (locked at `e700b807`) | `docs/research/WP-0059/review/target_gaps_3624.csv` (`1,510,385 B`, `3f9a48c3...`) | Locked 3,624 keyed target rows (incl. empties) | `gap_index`, `L_ns`, `C_*`, `B25_*`, `B100_*`, `B250_*` |
| Preserved unchanged (locked at `e700b807`) | `docs/research/WP-0059/review/target_attribution_rows.csv` (`1,233,448 B`, `d44470ac...`) | Locked 14,496 per-gap attribution rows across `C`/`B25`/`B100`/`B250` | `W_ns`, `J_merged_ns`, `J_indiv_ns`, `samples_*` |
| Added | `docs/research/WP-0059/review/verify_post_lock.py` | Post-lock independent reconciliation & supplementary audit script | `verify_lock_integrity`, `verify_timing_and_denominators`, `verify_operators_sites_observer_and_context`, `verify_waits_kernel_and_symbols` |
| Added | `docs/research/WP-0059/review/verification_results.json` (`e905d73d...`) | Machine-readable post-lock verification outputs | `lock_integrity`, `timing_reconciliation`, `operators_sites_observer_context`, `waits_kernel_symbols` |
| Added | `docs/agent-reports/eld-math-reviewer/WP-0059/002_2026-12-08_review_eld-math-reviewer.md` | This canonical independent review report (uncommitted; chair publishes) | — |

---

## Decisions and rationale

### 1. Exact Timing Reconciliation (`0` Mismatches) & `B` vs. `B ∩ Running` vs. `J`

Across all `6,973` gaps (`811,619,372 ns`), calibrated clocks reproduce identically (`H->Q = [-5798902035602112, -5798902035597712] ns`, width `4,400 ns`; primary `D->H = [-10,646, 104,154] ns`; conditional scalar `D->H = [-10,646, 5,256] ns`; global `sum L = 193,479,153` primary / `592,897,801` scalar). Comparing locked `e700b807` outputs against chair `evidence/` yields **zero numeric discrepancies**:
- `all-gaps.jsonl.gz`: `0 / 6,973` mismatches (convention difference only: chair `gap_index` is 1-based `1..6973`, locked CSV is 0-based `0..6972`, exact `+1` shift verified on every row).
- `target-rows.jsonl.gz` vs. `target_gaps_3624.csv`: `0 / 3,624` mismatches across correlations, forwards, `L_ns`, `C`, and `B100` endpoints (chair encodes empty intervals as `[a, a)`, locked CSV as `""` with `empty=1`).
- `attribution-rows.jsonl.gz` vs. `target_attribution_rows.csv`: `0 / 14,496` mismatches on `W_ns`, all four scheduler states, `outside_api`, `cudaLaunchKernel`, `api_uncertain`, `matching_scope`, `scope_uncertain`, `J_ns`, and sample counts.
- `time-summary.json`: `0 / 32` mismatches across all `24` (`cal × target × forward × 25/100/250 µs`) cells and `8` full-`C` cells.
- `sample-denominators.json`: `0 / 48` mismatches (`39` nonzero rows present + `9` omitted zero-sample `25 µs` rows).
- `clock-sensitivity.json` (`0`, `±100`, `±500 ns` on `[v, w]`): `0 / 12` mismatches. At `±100 ns` (`>8×` the observed `12 ns` host-grid phase shift between `scopes`/`operators` `% 100 == 12` and `api` `% 100 == 0`), scalar `100 µs` `J` moves only `-0.45%` (`mlp`: `35,674,608 -> 35,515,408 ns`) and `-0.58%` (`router_qk`: `35,549,273 -> 35,344,173 ns`); at `±500 ns`, `-2.22%` (`34,883,034 ns`) and `-2.88%` (`34,523,773 ns`).

**Why `100 µs B`, `B ∩ Running`, and `J` must stay strictly separated:**

| Cal / Target (Pooled `201+202`) | `C` Run / Wait (ns) | `100µs \|B\|` (ns) | `100µs` Run / Wait (ns) | `100µs` Out-API / `cuLK` (ns) | `100µs J` (ns) | `100µs` Exact/Samp (`B` \| `B∩R` \| `J`) |
| --- | --- | ---: | --- | --- | ---: | --- |
| Primary `mlp` | `15,951,472` / `38,580,635` | `10,947,763` | `10,852,739` / `0` | `10,852,739` / `0` | `10,264,849` | `0/9` \| `0/9` \| `0/9` |
| Primary `router_qk` | `7,700,494` / `43,167,971` | `3,643,796` | `3,615,484` / `16,912` | `3,595,307` / `16,077` | `3,494,680` | `1/2` \| `1/2` \| `1/2` |
| Scalar `mlp` | `65,737,191` / `38,594,900` | `49,264,851` | `49,166,927` / `0` | `41,004,137` / `5,736,116` | `35,674,608` | `1/40` \| `1/40` \| **`0/30`** |
| Scalar `router_qk` | `58,821,891` / `43,317,700` | `51,081,109` | `51,051,097` / `16,912` | `36,719,356` / `10,178,430` | `35,549,273` | `7/46` \| `7/46` \| **`7/34`** |

- In scalar `100 µs` `mlp`, the **only** exact leaf in `B` (`ntdll!RtlQueryPerformanceCounter`) and `8/9` unresolved leaves lie **outside `J`**; inside `J` itself there are **`0/30` exact leaves** (`29` module-only, `1` unresolved, including `3` `cupti64_2025.3.0![unresolved]`).
- In scalar `100 µs` `router_qk`, **all `11` unresolved leaves in `B` lie outside `J`** (mostly kernel submission stacks inside earlier `cudaLaunchKernel`), whereas **all `7` exact leaves** (`2 RtlFreeHeap`, `1 RtlAllocateHeap`, `1 memset`, `1 RtlGetSystemTimePrecise`, `1 RtlRunOnceExecuteOnce`, `1 RtlReleaseSRWLockExclusive`) plus `27` module-only leaves lie inside `J` (`0` unresolved in `J`).
- In full `C` for `router_qk`, `W` exceeds `W ∩ Running` by `1` sample on both envelopes (`9 vs 8` primary, `58 vs 57` scalar): the live empty-stack witness `qpc = 54500866620400` recorded during `ready` (`3.9 µs` pre-switch).
- Separate diagnostic estimands (locked `independent_results.json`, distinct from canonical pointwise `J`): shift-invariant host-joined `min_J` at scalar `100 µs` is `39.229 ms` (`mlp`, `+3.554 ms` erosion loss) and `40.064 ms` (`router_qk`, `+4.515 ms`), while outer feasible hulls `J_outer` reach `43.101 ms` (`mlp`) and `44.769 ms` (`router_qk`).

### 2. Operator Residence, Occurrence Erosion, Observer Brackets, and Primary-Only Gate Rank

Independent recomputation from `operators.json.gz` (`22,454` unique `cpu_op` spans, `0` zero-duration, `0` crossing, bound to `window-trace.json` SHA-256 `b766598b...`), `observer.json`, and `attribution-rows.jsonl.gz` matches all `180` invocations (`source-invocations.jsonl.gz`), `operator-site-map.jsonl.gz`, `48/48` `operator-summary.json` rows, and `context.json` strata to `0 ns`:
- **Template match & subtypes (`180/180 = 100%`):** `dense` (`2/2`, weights `(6848,1280)/(1280,6848)`), `shared expert` (`22/22`, `(1792,1280)/(1280,1792)`), `routed expert` (`132/132`, `(896,1280)/(1280,896)`), and `router` (`24/24`, `(128,1280)`). Confirming Claude `/004`, **`gate` vs. `up` is never shape-separated** (`w0 == w1` by construction) and rests on call order (`linear -> silu -> linear -> mul`) conditioned on pinned `_sparse_base_impl.py:517` (`86da9c56...`).
- **MLP caller stratification splits two distinct regimes:** under scalar, `routed expert` (`660` gaps) carries **`80.7%` (`28.802 ms` = `15.004 + 13.799 ms`) of `100 µs J`** with `0.000 ms` terminal wait, whereas `shared expert` (`110` gaps) carries **`96.5%` (`37.227 ms`) of full-`C` MLP waiting** (including both long MLP waits) and only `17.6%` (`6.263 ms`) of `100 µs J`; `dense` carries `1.7%` (`0.609 ms`).
- **Merged-label vs. individual-occurrence erosion:** `0 ns` difference on `wp55/*` native scopes, root sites (`J_site_ns` vs. `J_root_id_ns`), and `mlp` operators; nonzero on `router_qk` fine-grained `cpu_op` spans (`J_opname_ns > J_op_id_ns` by `43.9 / 45.5 µs` primary `100 µs` and `158.6 / 163.7 µs` scalar `100 µs` across consecutive identical-name ops).
- **Observer brackets & residence vs. exclusive time:** `observer.json` matches `520/520` `wp55/*` tags (`0` unqualified, `5,794,400 ns` total outer callback enclosure). Confirming Claude `/004`, `J_callback_ns = {"unclassified": J}` (`0 ns` overlap with `J`) is **structural** because `mlp`/`router_qk` contain no tagged child scopes; in-range observer tails fall into between-root `outside` time—which in scalar `100 µs` MLP `J` is **`4.199 ms` (fwd 201) and `3.697 ms` (fwd 202)** (`22.1%` of `J`, larger than any single operator site!), while `aten::mm` self-time outside CUDA APIs is `5.171 / 4.516 ms` (`27.2%` of `J`). In scalar `100 µs` router-QK `J`, `uncertain` (`5.273 / 5.180 ms`) + `outside` (`3.849 / 3.629 ms`) leave `50.4%` unclassified by root site. Because `with_stack=False` and `profile_memory=False`, every row's **`exclusive_unobserved_function_bounds_ns = [0, J]`** is mandatory: Tier A operator residence cannot separate stock dispatch from allocator/locking or Kineto `record_shapes`/CUPTI overhead.
- **Conditionally robust primary-only gate rank (fragility proved):** `gate projection` is `dominant` on `8/8` primary MLP rows (and `input sanitize` on `2/2` primary `25 µs` router-QK rows)—and remains dominant on primary `100 µs` MLP even if between-root `outside` is assigned to `l_{other/instrumentation}` (`[3.358, 3.570]` vs. `other [0.894, 1.106]` in fwd 201; `[2.898, 3.076]` vs. `[0.532, 0.709]` in fwd 202). However, this rank is **strictly conditional on the shrunk primary core `J(primary)`** (long-gap pre-first-launch stratum):
  1. Under **scalar**, **`0/16` rows are dominant**; at `100 µs` MLP, `other/instrumentation` (`outside`) has the largest lower bound (`4.199` / `3.697 ms`), overlapping `gate` (`[3.803, 6.380]` / `[3.279, 5.950]`), `up`, and `down`.
  2. Under the **true-domain clock-uncertainty outer hull `J_outer`**, **`0/10` primary dominant rows survive**: `|J_outer \ J|` is `8.869–18.960 ms` on primary MLP (`16.462 / 16.375 ms` at `100 µs`) and `13.956–14.124 ms` on primary `25 µs` router-QK, far exceeding every `l_winner - max u_competitor` margin.

### 3. Three Long Waits, Inert Sleep Control, Kernel Frames, Aliases & Scope of Causality

Independent verification of `wait-selection.json`, `waits.json`, `control-waits.json`, `wait-witnesses.json`, `context.json`, `page-02-kernel.json`, `control-01-kernel.json`, and `page-02/control-01-stack-check.json` (`0` neighbor mismatches, `begin <= rva < end` verified on every named kernel/user frame and `11/11` `sample-symbols.jsonl.gz` rows):

| Wait | Span / Target (`C` / `B250` / `B100`) | Enclosing / Neighboring Ops | Stream-7 Possible GPU Corrs (`pri` / `sca`) | Kernel Blocking Stack (36 frames, depths `0..35`) & Ready DPC Prefix (`16` common frames) |
| --- | --- | --- | --- | --- |
| P1 (`54501055177100`) | `16.8479 ms` (`moe_shared` `mlp`: `16.848` / `0.120` / `0 ms`) | Inside `aten::linear`/`matmul`/`mm` (`gate projection`); neighbors `reshape` (`175.9–180.3 µs`) / `_unsafe_view` (`281.4–285.8 µs`) | `[]` / `[]` | `cublaslt64_13` (depth 36, unqualified CodeView) $\to$ `ntoskrnl` (`35..26`) $\to$ **`RtlWalkFrameChain` (25)** $\to$ `ntoskrnl` (`24..18`) $\to$ **`IofCallDriver` (17)** $\to$ **`fltmgr.sys` (16–15)** $\to$ **`IofCallDriver` (14)** $\to$ **`ntfs.sys` (13–10)** $\to$ **`KeWaitForMutexObject` (9, alias `KeWaitForSingleObject`)** $\to$ `ntoskrnl` (`8..0`). Ready DPC (`4` withheld): **`storport.sys` (13–12)** $\to$ **`IofCompleteRequest` (11)** $\to$ **`classpnp.sys` (9)** $\to$ **`IofCompleteRequest` (8)** $\to$ **`ntfs.sys` (6)** $\to$ `ntoskrnl` (`5..0`). |
| P2 (`54501423699100`) | `20.3426 ms` (`moe_shared` `mlp`: `20.343` / `0` / `0 ms`) | Inside `aten::linear`/`t` (`up projection`); neighbors `transpose` (`73.8–78.2 µs`) / `matmul` (`206.2–210.6 µs`) | `[]` / `[]` | `torch_cpu` (depth 36, unqualified) $\to$ same 36-frame kernel chain (differs from P1/P3 only at `ntoskrnl` depths `23–24`: RVAs `2984387`/`2980790` vs `2987763`/`2980935`). Identical 16-frame Ready DPC (`41` withheld). |
| P3 (`54501536822300`) | `35.2471 ms` (`router_qk`: `35.244` pri / `35.247` sca; `0` in `B250`/`B100`) | Outside ops (`[]`); neighbors `mul` (`83.0–87.4 µs`) / `slice` (`171.7–176.1 µs`, `rotary application`) | `[81857]` (first `2.675 µs`) / `[]` | `torch_python` (depth 36, unqualified) $\to$ **bit-exact identical** to P1 across all `36` kernel frames. Identical 16-frame Ready DPC (`1` withheld). |
| Control (`53800390237500`) | `35.3228 ms` (`wp58/intentional` `35 ms` sleep) | Before `aten::add_` | n/a | `ntdll!NtWaitForMultipleObjects` (13) $\to$ `ntoskrnl!ObWaitForMultipleObjects` (10 of `13`, all `ntoskrnl`). Ready DPC: `11` frames, all `ntoskrnl`; header `waker_class = "other process"` (`ReadiedFromDPC`). |

- **Control qualification & confirmed Claude `/004` findings:** On all four waits (P1–P3 + control), `out` and `in` blocking stacks are identical (one TraceEvent `BlockingStack` witness, not two), and `ReadiedFromDPC` proves header `waker_class` records only the interrupted CPU context, not a causal actor. `mode` (`108` page / `109` control) remains unqualified, and `kernel.ps1:17` / `wait_stacks.ps1:34` hard-code `* 100L` (valid here since `qpc_hz = 10,000,000`, but should read `QPCFreq`).
- **Export aliases (`wait-witnesses.json`):** `KeWaitForMutexObject` shares its exact export RVA (`begin=3097456, end=3101556`) with `KeWaitForSingleObject` in `ntoskrnl` (`f6f275f6...`), so export-table resolution cannot distinguish the two aliases; `IofCallDriver`, `RtlWalkFrameChain`, and `IofCompleteRequest` have singleton exports.
- **Right scope of causality & alternate interpretations:**
  - *Established:* All three page waits (`72.4376 ms` = `61.3%` of interior waiting, `0 ns` in `B100`) are kernel filesystem/storage I/O waits entered without a user syscall stub from three different DLLs along an `RtlWalkFrameChain` path (`fltmgr.sys`/`ntfs.sys`) and completed by a `storport.sys`/`classpnp.sys`/`ntfs.sys` DPC, while observed stream 7 was idle (except a possible `2.675 µs` primary-only overlap on P3). They are **not** CUDA/WDDM waits on stream 7.
  - *Not closed by this archive:* `page-02-kernel.json` `event_types_checked` contains **zero** `PageFault`, `FileIO`, or `DiskIO` event classes; `ntoskrnl` depths `26–35` and `18–24` are unnamed RVAs; and all three depth-36 user frames (`cublaslt64_13`, `torch_cpu`, `torch_python`) have `guid = 00000000-...`, `age = 0` (`unqualified local candidate; archive CodeView absent or different`). Thus, **WPR/ETW stack-walk–induced hard paging of cold PE unwind/code pages** is the leading interpretation, while an alternative kernel `RtlWalkFrameChain` caller or cold-start NTFS paging unrelated to WPR cannot be ruled out solely from archived exports. Similarly, inside `100 µs J` (`35.675` / `35.549 ms` scalar), stock CPU dispatch/allocator cost vs. Kineto `record_shapes`/CUPTI/WPR observer inflation (`~3.4×` traced forward wall time vs. ordinary decode mean) remain competing explanations.

---

## Verification

| Check / exact command | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `python -I -B docs/research/WP-0059/review/reconstruct_wp0059.py` (pre-opening lock) | Windows, Python `3.12.10` stdlib; `e700b807` | `9/9` controls passed; `6,973` gaps, `3,624` target rows, `14,496` attr rows, `24` cells, `193,479,153` / `592,897,801 ns` | `docs/research/WP-0059/review/{independent_results.json,target_gaps_3624.csv,target_attribution_rows.csv}` |
| `python -I -B docs/research/WP-0059/review/verify_post_lock.py` | Windows, Python `3.12.10` stdlib; `3dc13c16` | `LOCK_UNCHANGED=True`; `0` mismatches across gaps/target/attr/summary/denominators/sensitivity/operators/context/waits; `180/180` invocations; `10` primary dominant (`0/10` outer-hull survival); `11/11` sample symbols | `docs/research/WP-0059/review/verification_results.json` (`e905d73d...`) |
| Re-executed `controls.py`, `time_join.py`, `operator_join.py`, `context.py`, `extra_checks.py sensitivity` into isolated scratch | Windows, Python `3.12.10` `-B`; `3dc13c16` | All 5 exited `0`; `12/12` controls matched `constructed-controls.txt`; **`11/11` chair evidence files reproduced byte-for-byte** | Scratch comparison against `docs/research/WP-0059/evidence/` |
| Private ETL/ETLX (`known.etlx`), raw Kineto (`window-trace.json`), installed `_sparse_base_impl.py` / PE binaries | **Not run** (private custody / out of reviewer scope) | Accepted conditional on chair SHA-256 bindings in `inputs.json` and `supporting-inputs.json` | `docs/coordination/WP-0059/{inputs.json,supporting-inputs.json}` |

---

## Review map

- Independent locked implementation & post-lock verification: `docs/research/WP-0059/review/{reconstruct_wp0059.py,independent_results.json,target_gaps_3624.csv,target_attribution_rows.csv,verify_post_lock.py,verification_results.json}`
- Chair code audited: `docs/research/WP-0059/{intervals.py,time_join.py,controls.py,compare.py,bind_sites.py,operator_join.py,observer.py,context.py,extra_checks.py,point_witnesses.py,project_ops.py,waits.py,wait_witnesses.py,kernel.py,wait_stacks.ps1,kernel.ps1}`
- Chair evidence verified: `docs/research/WP-0059/evidence/{all-gaps.jsonl.gz,target-rows.jsonl.gz,attribution-rows.jsonl.gz,time-summary.json,sample-denominators.json,clock-sensitivity.json,constructed-controls.txt,operators.json.gz,source-invocations.jsonl.gz,operator-site-map.jsonl.gz,operator-rows.jsonl.gz,operator-summary.json,observer.json,context.json,waits.json,control-waits.json,wait-witnesses.json,page-02-kernel.json,control-01-kernel.json,page-02-stack-check.json,control-01-stack-check.json,sample-symbols.jsonl.gz}`
- Peer independent audits integrated: `docs/agent-reports/eld-owner-probe/WP-0059/{001_2026-12-08_research_eld-owner-probe.md,004_2026-12-08_review_eld-owner-probe.md}`

---

## Risks, disagreements, and unfinished work

- **No numeric disagreement** with `eld-coordinator` or `eld-owner-probe`. All label qualifications raised in Claude `/004` (`gate`/`up` source-conditioned ordinal, primary-only dominance fragility, structural `J_callback = 0`, non-causal DPC `waker_class`, single `BlockingStack` witness, unqualified `mode`) are independently confirmed and strengthened here by exact `0/10` outer-hull survival and `B` vs. `J` sample separation (`0/30` exact in scalar MLP `J`).
- **Remaining discriminating witness (proposal only; no capture released):** Because the cold-loaded traced window ran `~3.4×` slower than ordinary decode with `72.4 ms` of `RtlWalkFrameChain`/NTFS waits and `[0, J]` exclusive mechanism bounds, the smallest discriminating observation before any code optimization is a **separately released counterbalanced warm observer-dose comparison** on the same 363-ID page (unprofiled stock vs. Kineto without `record_shapes` vs. Kineto with `record_shapes` vs. +WPR, ordinary synchronized wall time per page, exact 363-ID/text/page/stop parity). Only if substantial host-issue gap persists on warm unprofiled forwards should a narrow, control-qualified two-site bracket test separate routed-expert dispatch/loop overhead from allocator or submission work.

---

## Handoff

- **Next action / owner:** `eld-coordinator` integrates `verify_post_lock.py`, `verification_results.json`, and this unchanged report `/002`, publishes WP-0059 `/003` final disposition preserving all evidentiary ceilings above, and updates `INDEX.md` / `CURRENT.md`.
- **Branch / revisions:** `review/wp-0059-cpu-attribution`; inspected `3dc13c16b4fcc372ca70028a00c49ef08b4ad2ba`; pre-opening lock `e700b807cad79aa97ac0c914a66177082690a441` (`32c13b41` byte preservation) intact.
- **Publication receipt:** Uncommitted in `w052-math` by instruction (no commits, ledger edits, or pushes performed); remote confirmation pending coordinator publication.
