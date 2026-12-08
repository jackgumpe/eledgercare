# WP-0059 / 001: Pre-freeze source, observer and wait critique of the CPU-attribution handoff

- Report path: `docs/agent-reports/eld-owner-probe/WP-0059/001_2026-12-08_research_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0059, eld-owner-probe /001 (reservation commit `982fc586ee3f5e6f966edab9e77d5f76f86b20c6`)
- Category: research (independent critique; this is not a review of an implementation and not a replay)
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`). The binding requests high effort. This session cannot see the effort setting the backend applied.
- Session: `570094af-4623-4883-9e47-4bbdb3ee9793`, as recorded by the chair in `WP-0059/claude-id`. I cannot verify this ID from inside the session.
- Execution environment: Claude Agent SDK CLI on Windows. Only read, search and write file tools were available. There was no shell.
- Published by: eld-coordinator (chair), to publish unchanged
- Timestamp: 2026-12-08 (the session cannot see UTC time of day)
- Repository / branch: eLedgerCare, `research/wp-0059-cpu-binding`, worktree `w052-native`
- Base revision: `982fc586ee3f5e6f966edab9e77d5f76f86b20c6`
- Deliverable revision: none. I wrote this file but did not commit it, because this session has no git access. The chair commits it.
- Related: handoff `WP-0059/source/handoff.txt` (the text of the 8-page December 8 PDF); WP-0058 /001 `291dce63`, /002 `2f67a5c3`, /003 `c815d41c`
- Status: ready-for-review
- Next owner: eld-coordinator (protocol freeze), then eld-math-reviewer

## Summary

The handoff's interval algebra (Eqs. 1–8) is sound as stated. I see five places where the protocol could still produce a confident wrong answer about **where to invest**. None of them needs new capture to fix.

1. **Observer contamination is first-order, not a footnote.** The traced forwards ran at about 435 ms each. The ordinary page mean is about 127 ms per forward. On the same page, the instrumented excess (about 616 ms over two forwards) is comparable to the whole scalar pre-issue lower bound (592.9 ms). The target set in Eq. (7) is time that is running, inside a native range and outside recorded API calls. That is exactly where Kineto per-op recording, sys.monitoring callbacks and QPC timestamping run.
2. **"MLP" is mostly routed experts.** 132 of 156 `wp55/mlp` ranges are routed-expert calls inside the stock `moe_infer` loop. Eq. (7) intersects with the matching label, so by construction it excludes the loop and the `.cpu().numpy()` sync that precede them.
3. **Wait-site evidence is in the wrong event as specified.** On Windows ETW, the stack that shows where a thread blocked comes with the CSwitch that switches it back *in*. The handoff asks for an "outgoing stack". The stack on the outgoing switch belongs to whatever thread runs next. The WP-0058 decoder also discarded the readying thread, wait mode and all switch stacks. The private ETL may still hold them.
4. **Source identity at line level is not in the archive.** The profiler ran with `with_stack=False`, and CPython 3.12 frames are opaque in Windows native stacks. Op-to-source binding must go through External-id joins and a per-function operator template. Anything that fails the template stays unresolved.
5. **The pre-issue composition can be computed on the host clock alone.** Only the decision *whether* the GPU was idle needs the contested device envelope (primary vs scalar). The decision *what the thread did* does not.

I ran nothing: no replay, no runtime, no GPU, no capture. All handoff and WP-0058 numbers below are cited, not re-derived, except the arithmetic I state explicitly.

## Objective and acceptance criteria

The assignment, per INDEX.md WP-0059 and the kickoff prompt, has four parts:

- Critique source/call-site and wait identification before the protocol freezes.
- Propose concrete amendments to site qualification, source identity, child operators, observer handling and long-wait/waker attribution.
- Identify distinctions that could change investment.
- Do this without runtime, GPU or new capture.

Completion means the chair has a pinned, original report that can be adopted or rejected one amendment at a time.

## Evidence used

- `WP-0059/source/handoff.txt`, all 8 pages
- WP-0058 coordinator /002 and Gemini /001 and /003, plus `docs/research/WP-0058/protocol.md`
- Source and evidence files: `project.py`, `decode.ps1`, `symbols.py`, `page/page-clocks.json`, `page/analysis.json` (head), `page/source.json`
- Bundle `replay.py` and `README.txt`
- WP-0055 `harness/wp55_observe.py` (the observer actually used) and `evidence/02-B1/observer.json`
- The stock-MoE reconstruction in `docs/research/WP-0017/engine/switches.py:704-742`, and WP-0015 Carbon /002 and /005, for `moe_infer` structure

## Findings that bear on the amendments

**F1. Observer dose (observed; derivation shown).**

| Measurement | Value | Source |
| --- | --- | --- |
| WP-0058 window, `end_ns − start_ns` | 1,001.314 ms | `page-clocks.json` |
| minus profiler start | −132.213 ms | |
| WP-0058, two forwards (Kineto CUDA + WPR CPU.Verbose) | 869.101 ms → **434.6 ms/forward** | |
| WP-0055 B1, two forwards (Kineto CUDA, no WPR): 495.380 ms − 37.832 ms start | **228.8 ms/forward** | `02-B1/observer.json` |
| Ordinary decode mean: `post_first_s` 45.865 s / 362 intervals (includes the instrumented window, so slightly high) | **126.7 ms/forward** | |

The ratios are about 1.8× for Kineto alone and about 3.4× with WPR added. The cause of each multiplier has not been measured. Each figure comes from one observation in a different session.

Implication: (434.6 − 126.7) × 2 ≈ 616 ms of the 829 ms traced span is instrumented excess, compared with 592.9 ms of scalar minimum pre-issue time. Most excess cost must land on the submitting thread, between or around launches, outside recorded API calls. Kineto RecordFunction with `record_shapes=True`, sys.monitoring callbacks and ETW stack walks all run there. CUPTI cost lands inside the API spans.

**F2. MLP population (observed counts; source-conditioned mapping).**
- `n_tags.mlp = 156` over two forwards, which is 78 per forward.
- The tag binds `type(layers[0].mlp).forward`. Per `wp55_observe.py:144`, that same code object serves the dense layer-0 MLP, the routed experts and the shared experts.
- With 12 layers (24 `decoder_layer` ranges) and 11 MoE layers (22 `moe`), 78 = 1 dense + 11 shared + 66 routed (k = 6). So 132/156 = 84.6% of MLP ranges are routed experts.
- In stock `moe_infer`, each MoE layer does a blocking `tokens_per_expert.cpu().numpy()` and then a Python loop over all 64 experts. The trace's 22 pageable device-to-host copies equal 2 forwards × 11 layers.
- Normalized: MLP has 757 labeled gaps / 156 ranges ≈ 4.9 per invocation, which fits 5 launch-bearing ops. Router-QK has 1,028 / 24 ≈ 42.8 per invocation.
- Scalar J_k per invocation: MLP 0.229 ms, router-QK 1.48 ms. Per labeled gap: 47.1 µs and 34.6 µs.

These are different cost shapes.

**F3. Launch-API residence is large and excluded.**
- 5.736 ms (MLP) and 10.178 ms (router-QK) of scalar terminal running time lay *inside earlier* `cudaLaunchKernel` spans. The host was still inside a launch call after the GPU had finished that kernel and gone idle.
- In WP-0058, issue-API union was 26.74 of 56.07 ms of rotary host scope.
- 22 of 105 definite-gap samples contained `NtGdiDdDDISubmitCommandToHwQueue`.

Eq. (7) removes this time from J_k. It is still pre-issue CPU cost, and the investment lever for it differs (fewer submissions or graphs, rather than lighter dispatch). CUPTI callback cost also sits inside these spans.

**F4. Decoder field loss (observed from source).** `decode.ps1:36-39` keeps, for each switch, only incoming/outgoing, old state and wait reason. For each ReadyThread it keeps only the timestamp. It drops all of the following:
- the CSwitch stacks
- `OldThreadWaitMode`
- the readying thread's PID/TID and CPU
- ReadyThread stacks and flags

`symbols.py` labels kernel frames `unknown`, so DPC/ISR and stack-walk work is invisible. It also reduces non-exported functions to module-only, discarding the RVA. The public projection keeps only `aten::{cos,sin,cat,_to_copy}` and no External ids (`project.py:46`).

**F5. Kineto configuration (observed).** `record_shapes=True`, `with_stack=False`, `with_modules=False`, `profile_memory=False` (`wp55_observe.py:211`). Per `source.json`, accelerate is absent, so there are no accelerate module hooks.

**F6. Leaf example of indistinguishability.**
- The only exact MLP terminal leaf was `ntdll!RtlQueryPerformanceCounter`. That call fits the observer (`perf_counter_ns` in `_push`/`_close`, Kineto and CUPTI timestamps) and also driver timing. Only the caller frame can separate them.
- Router-QK's `RtlAllocateHeap`/`RtlFreeHeap` leaves fit stock tensor and metadata churn and also `record_shapes` vector churn. With `torch_cpu` symbolized only at module level, these two are **an indistinguishable pair** in the archive.

## Amendments

Each amendment has three parts: the change, the observation that decides it, and its boundary.

### A1. Site qualification: qualify on the archived control, then add a host-clock composition

1. **Ground truth without capture.** The private WP-0058 control (`control-01`: staged matmul/add, a deliberate 35 ms sleep, and cold `cuLibraryLoadData`) has a known op sequence, a known wait site and waker (a timer firing for its own sleep), and a known running native region. Admit a decoder or join only if it recovers all three on the control:
   - 33/33 launch→op joins
   - the sleep's wait stack ending in the Python sleep path, with its readier classified as timer/self
   - the cold-load interval classified as running inside `nvcuda64`

   A failure disqualifies the method. It does not get reinterpreted. Add a negative control on the page: `wp55/stream_put` ranges must never be assigned to MLP or router sites.
2. **Host-clock composition R_i.** For each target successor *i*, let `R_i = [b_{p(i)}, a_i)` on host clock H, mapped to QPC as `[b_{p(i)} + w, a_i + v)`. Here `b_{p(i)}` is the exit of the previous worker CUDA API call. This interval contains all CPU work that produced launch *i*, and it involves no device clock (δ). Partition `R_i ∩ running` into the classes defined in A3. Use the δ envelopes only as weights: report the composition both for all of R_i and for `R_i ∩ C_i`.
   - Decides: whether the composition ranking is the same under primary, scalar and all-R_i. If it is, the primary/scalar dispute does not affect where to invest.
   - Boundary: a `cudaStreamSynchronize` or memcpy inside R_i is its own class, not "dispatch".
3. **Horizon in operations, not microseconds.** τ = 100 µs on a forward running about 3.4× slow covers roughly a third as much stock work as it would on an ordinary page. Add an op-count horizon alongside it, "since the previous launch-API exit", which is R_i. Keep 25/100/250 µs only as sensitivity settings.
4. **Integrity invariant.** On this single-stream, single-thread trace, in-order execution implies `f_i = a_i` for every gap. Any violation is a correlation error, not an attribution.

### A2. Source identity: pin what was installed and bind through operators

1. **Pin the installed bytes.**
   - The model's remote-code modules: path, SHA-256, `co_qualname`/`co_firstlineno`, from the live code objects already resolved by `resolve_tags`.
   - transformers 4.52.1 and the torch 2.13.0+cu130 wheel RECORD hashes.
   - For any upstream C++ cited, such as the `copy_` path behind `.cpu()`: the upstream commit plus proof that the header and version match, as WP-0058 did for `CUDAScalar.cu`.

   Do not treat upstream line numbers as installed source.
2. **Python site key** = (file SHA-256, qualname, call-line ordinal within the tag invocation). The archive cannot give this directly (`with_stack=False`; CPython 3.12 on Windows has no perf map). It must come from A2.3.
3. **Operator template.** For each target tag, derive from pinned source the ordered sequence of launch-bearing ops. For the MLP that is `linear(gate) → silu → linear(up) → mul → linear(down)`, given Python's left-to-right evaluation of `down(act(gate(x)) * up(x))`. Match every invocation exactly on op name, input dims and launch count.
   - Worked example: gate and up have identical weight shapes, so only their ordinal separates them.
   - Boundary: a cuBLAS path that issues two kernels, or a fused activation, breaks the template. The invocation is then marked unresolved. It is never matched to the nearest fit.
   - Router-QK, at about 43 launches per call, needs its own template from pinned source before freeze.
4. **Native key** = (module, PDB GUID+age, image size, primary unwind-function begin RVA from `.pdata`, following chained unwind entries). Function names are optional. This turns the module-only leaves (30 MLP, 28 router) into countable anonymous functions with no symbol download, and their callers may name them.
   - RVAs relative to a public build are not process addresses. The chair decides whether to publish them.
   - Kernel frames need module identity from kernel image loads. Fetching public kernel symbols is an outward network action and needs a chair decision. Module identity alone is enough for A5.
5. **Invocation key** = (forward, `decoder_layer` ordinal, parent tag, tag ordinal within parent, op ordinal). The MLP parent class is {dense: `decoder_layer`/layer 0; shared: `moe` outside `moe_infer`; routed: `moe_infer`}. Expert identity is not recoverable (routing indices are unrecorded) and is not needed.

### A3. Child operators: use the original Kineto tree, joined by External id

1. **Custody first.** The custodian verifies the original `window-trace.json` against two independent records: `page-clocks.json` `profiler_trace_sha256` = `b766598b…c975`, and the projection's `source_hashes`. A mismatch stops the source analysis.
2. **Join, don't guess.** Join each launch to its issuing `cpu_op` by External id. Use timestamp containment only as a cross-check; disagreement is a trace-integrity finding. Partition host time by innermost range across three families: wp55 tags, the `cpu_op` tree and recorded CUDA API. Use strict nesting. Crossing intervals, or equal stamps with no saved order, stay `ambiguous`. Any saved event-ordering field may break ties only if its semantics are verified on the control.
3. **Exclusive taxonomy for `R_i ∩ running`.** Declare it before freeze.
   - (a) recorded launch API
   - (b) recorded sync/memcpy API
   - (c) self time of the launch-bearing op
   - (d) self time of non-launching ops (views, slices, metadata, `aten::empty*` — allocator residence is visible here as an op name)
   - (e) inside a tag but outside any op (interpreter/module-call and observer tails)
   - (f) Python observer brackets (A4.2)
   - (g) other tag or untagged glue, including the `moe_infer` loop
   - (h) kernel/DPC/ISR on the worker's CPU, where detectable
   - (i) clock-edge/unknown

   Apply Eq. (8) bounds per class. Classes compatible with both observer and stock enter K(q) as such.
4. **Report the complement, not only J_k.** J_k (Eq. 7) is valid but by construction hides classes (a), (b) and (g). Those are exactly where the routed-expert loop and WDDM submission live.

### A4. Observer: make it a measured class, and forbid transfer to ordinary pages

1. Add an explicit `observer` category whose bounds come from Eq. (8). State in the protocol that no J_k, l_c or u_c value from this trace is an ordinary-page share. F1 is the reason.
2. **Python observer brackets.** The observer's private per-range `tags.json` records `host_start_ns` before `record_function` is created and `host_end_ns` after it exits. Both use `perf_counter_ns`, which is QPC on Windows. The intervals `[host_start_ns, range_start)` and `[range_end, host_end_ns)`, mapped via η, are a **lower bound** on observer cost at each of the 520 range boundaries. The callback prologue before `host_start_ns` cannot be separated and goes in the compatible-with-both class. The custodian should confirm that the WP-0058 `tags.json` is retained. WP-0055's counterpart is public.
3. **Kineto per-op and CUPTI cost** cannot be separated from stock self time inside an op range in the archive. Classify it as compatible-with-both. Samples whose leaf or caller is in `cupti64` or a profiler-namespace op count as observer.
4. **ETW cost.** Kernel stack-walk frames on the worker (resolved to module per A2.4) count as observer.
5. **QPC leaves** go to the observer only if the caller frame is `python312`'s time path or an observer-identified function. Otherwise they are compatible-with-both (F6).

### A5. Long waits and waker: re-decode the retained ETL; name the right stack

The three Executive waits (35.247, 20.343 and 16.848 ms) total 72.4 ms, or 61.3% of all waiting. They had no overlapping recorded API.

1. **Re-decode, no capture.** For every worker CSwitch, record:
   - `OldThreadWaitMode` (kernel vs user)
   - reason, CPU and priority
   - the stack on the **incoming** switch that ends each wait (in WPA terms, "New Thread Stack"), which is the wait site

   For every ReadyThread with `AwakenedThreadID = 20168`, record the header PID/TID, CPU, flags and readying stack. First confirm that the session captured stack walks for CSwitch and ReadyThread. If not, wait site and waker remain missing observations.
2. **Correct the terminology.** The stack on the worker's outgoing CSwitch belongs to the *next* thread. It may belong to another process, so it is both misattribution and a privacy risk. Verify the semantics on the control's 35 ms sleep (A1.1) before applying them to the page.
3. **DPC/ISR readiers.** A ReadyThread raised from a DPC carries the *interrupted* thread in its header. Classify the readier from the stack (DPC/ISR frames and the kernel module) as one of:
   - a same-process thread (by its start-address module)
   - a system thread
   - DPC/ISR (with module)
   - timer expiry
   - another process (class only)
   - unresolved

   Never classify a DPC-readied wait by the interrupted thread's process.
4. **Device state during the wait** (from the public trace; both envelopes): was our stream idle for the whole wait? If it was idle and no API was open, the wait is not a hidden sync on our work.
5. **Decision table per wait:**
   - Wait site in our user frames (CRT or I/O, `python312`, `torch_cpu`) → code site.
   - Wait site in the graphics kernel or display driver, readied by a GPU DPC, with our stream idle → driver, residency or desktop dependency (environment, not code).
   - Readier is another of our threads, such as a CUPTI or Kineto worker → observer.

   Apply the same procedure to the 261 short waits (45.8 ms) in aggregate.

## Distinctions that could change investment

| Distinction | Current evidence | Archive observation that decides | Consequence |
| --- | --- | --- | --- |
| Observer vs stock CPU (F1) | Traced forward ≈3.4× ordinary; excess ≈ whole pre-issue bound | A4 brackets plus class bounds; if still unresolved, a dose comparison (record_shapes on/off × WPR on/off, ordinary synchronized wall time per forward; separate release) | If the observer-only lower bound dominates J_k, MLP or router "dispatch" work chases an artifact |
| Routed-expert loop/sync vs MLP-internal dispatch (F2) | 84.6% of MLP ranges are routed; Eq. (7) excludes the loop | R_i composition split dense/shared/routed; class (g) and (b) share before the first launch of each routed expert | Batched/packed expert dispatch (WP-0017 S1b class) vs fusing inside the MLP |
| Many-launch vs per-launch cost (F2) | Router-QK ≈43 launches/call; MLP ≈5 | Per-invocation R_i sums and per-launch medians by class | Fusion or graphs for router-QK vs slimmer dispatch |
| WDDM submission inside launch API vs Python/ATen (F3) | 5.7/10.2 ms of terminal running time inside earlier launches | Class (a) share of R_i; launch-API duration vs kernel duration | Graph capture or submission batching vs interpreter work |
| Long wait: our dependency vs environment (A5) | 72.4 ms Executive, no API overlap, reason generic | A5 wait site, readier and device state | A code fix vs a desktop/driver/residency constraint that no code change in this repo removes |

Hypotheses for the chair to freeze. Comparator: the same archived execution. Unit: the target successor gap. Metric: ns of `R_i ∩ running` by class. Denominator: total `R_i ∩ running` per label and forward. Clock-edge and unknown time stays in the denominator as its own class.

- **H1:** the observer-only lower bound is below 25% of J_k. Falsified if it is at least 25%.
- **H2:** for MLP, classes (b) and (g) in routed invocations exceed class (c) within MLP ranges. Falsified if the reverse holds.
- **H3:** the composition ranking is the same under primary, scalar and all-R_i. Falsified by any rank inversion among the top three classes.

The 25% threshold is my proposal. The chair should set or replace it before exposure.

## Smallest discriminating next step

The custodian performs a single offline re-decode and re-projection of the retained WP-0058 control and page originals, with no new run. It should add:
- the full `cpu_op` tree with External ids and dims
- `tags.json` observer brackets
- CSwitch/ReadyThread fields and stacks
- anonymous native function keys and kernel modules

Qualify the method on the control (A1.1) first. Then compute the A3 composition of `R_i ∩ running` for MLP (dense/shared/routed) and router-QK, weighted under both envelopes, and the A5 table for the three long waits.

Request a separately released observer-dose capture only if H1 remains unresolved. Any speed claim still requires the handoff's counterbalanced ordinary-page protocol.

## Verification

| Check / operation | Result | Evidence |
| --- | --- | --- |
| Read the handoff text (8 pages) and the WP-0058 /001, /002, /003 records and protocol | Done | paths above |
| Inspected the observer config and callbacks | `record_shapes=True`, `with_stack=False`; `record_function` entered inside the PY_START callback | `wp55_observe.py:207-221, 341-372` |
| Inspected decoder and projection field retention | F4 as stated | `decode.ps1:36-39`, `project.py:46-72` |
| Arithmetic in F1 and F2 | Shown inline | `page-clocks.json`, `02-B1/observer.json`, /003 table |
| Did not run `replay.py`, `witnesses.py` or `sensitivity.py`, and did not decompress the timeline | No shell in this session. All handoff and replay numbers are cited, not reproduced. | — |
| Did not verify bundle `SHA256SUMS.txt` or the PDF/ZIP hashes | Not run | — |
| Did not inspect the installed stock `moe_infer`. Its structure is taken from the repo reconstruction and WP-0015 citations. | Must be pinned per A2.1 | `WP-0017/engine/switches.py:704-742` |
| Commit, push and remote verification | Not done (no git access) | Chair to commit |

Untested premises:
- **ETW stack semantics (A5.2).** The incoming CSwitch carries the wait-site stack, and DPC readiers carry the interrupted thread in the header. Both are standard Windows behaviour as I understand it. Neither has been checked against this ETL. A1.1 tests them.
- **Kineto's API blocklist.** "Outside recorded API" is not the same as outside CUDA: Kineto does not record some runtime calls. That set depends on the version and should be checked for torch 2.13.0+cu130.

## Risks, disagreements and unfinished work

- F1's ratios come from single observations in different sessions; WP-0056 found 18.5% spread across unprofiled reads. The direction is not in doubt, but the size of each multiplier is approximate.
- If the ETL lacks switch stacks, or the WP-0058 `tags.json` or the original Kineto export was not retained, the related amendments yield missing observations, not negative results.
- I do not dispute the handoff's mathematics, its replay numbers or the WP-0058 disposition.

## Handoff

- **Next action:** the chair adopts, amends or rejects A1–A5 and H1–H3 before protocol freeze, and commits this file unchanged.
- **Next owner:** eld-coordinator, then eld-math-reviewer.
- **Branch:** `research/wp-0059-cpu-binding`. Base `982fc586ee3f5e6f966edab9e77d5f76f86b20c6`.
- **Deliverable and publication SHAs:** none from this session. Remote confirmation is pending the chair's commit.
