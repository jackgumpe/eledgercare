# WP-0059 / 004: Non-author audit of frozen source-site, observer and wait evidence

- Report path: `docs/agent-reports/eld-owner-probe/WP-0059/004_2026-12-08_review_eld-owner-probe.md`
- Sequence reservation: /004 as assigned by eld-coordinator in this session. INDEX.md at the inspected revision does not yet list /004.
- Category: review (non-author). I authored the pre-freeze critique /001. I did not author any WP-0059 source or evidence reviewed here.
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`). The binding requests high effort. The effort the backend actually applied is not visible to this session.
- Session: `570094af-4623-4883-9e47-4bbdb3ee9793`. The coordinator recorded this ID; I cannot check it from inside the session.
- Execution environment: Claude Agent SDK CLI, Windows. Only file read, search and write tools were available. There was no shell, no Python and no git.
- Published by: eld-coordinator, who will publish these bytes unchanged
- Timestamp: 2026-12-08 (the session cannot see the UTC time of day)
- Repository / branch: eLedgerCare, `research/wp-0059-cpu-binding`, worktree `w052-native`
- Inspected revision: `b7be1f38791997dc3f46ffc5b4b49ad59f8e38b1`. I read this SHA from the branch ref file because no git command was available.
- Deliverable revision: none. The file is written but not committed.
- Previous report: WP-0059 /001 (unchanged)
- Status: ready-for-review
- Next owner: eld-coordinator

## Summary

I inspected the frozen code at the revision above and the public-safe evidence.

- **Code:** `bind_sites.py`, `operator_join.py`, `observer.py`, `project_ops.py`, `intervals.py`, `controls.py`, `waits.py`, `wait_stacks.ps1`, all under `docs/research/WP-0059/`.
- **Evidence:** `evidence/waits.json`, `control-waits.json`, `control-selection.json` and `operator-summary.json`.
- **Context:** the original observer, `docs/research/WP-0055/harness/wp55_observe.py`, and `docs/coordination/WP-0059/{protocol.md,inputs.json}`. I consulted the chair's private projection excerpt only to read observer pairing and sample denominators. Nothing private is reproduced here.

**Verdict.** The interval and partition code matches the frozen protocol. The chair correctly declines to turn residence into exclusive instruction time: every row carries `exclusive_unobserved_function_bounds_ns = [0, J]`. Four of the evidence's labels say more than the evidence supports:

1. Gate vs up is identified by ordinal plus the pinned source, not by any observed property.
2. The primary-envelope "gate projection dominant" result is a property of a sub-population.
3. `waker_class` under `ReadiedFromDPC` names an interrupted context, not a causal actor. The control demonstrates this.
4. `J_callback_ns = 0` is true by construction and says nothing about observer cost inside the target ranges.

**How each claim was established:**
- **Source reading:** all code-semantics claims.
- **Arithmetic I did by hand:** the totals and differences quoted below.
- **Not run:** any script, gz decompression or hash check.

## 1. Does operator order and shape identify gate, up and down?

From reading `bind_sites.py:5-23,34-37`, an MLP invocation is accepted only if all of the following hold:
- its root operators are exactly `[linear, silu, linear, mul, linear]`;
- they are strictly sequential;
- there are three `aten::linear` calls with weights `w0 == w1`, `w2 == reversed(w0)`, and the input's last dimension equal to the weight's last dimension.

What this identifies:
- **Down projection:** identified by shape and position. It is the only linear whose weight is the transpose of the others. This needs intermediate ≠ hidden size, which the transpose test implicitly requires.
- **Gate vs up:** never separated by shape, because `w0 == w1` is a required condition. The only separation is ordinal: the first linear is followed by `silu`, the second by `mul`. Labelling ordinal 0 "gate" and ordinal 2 "up" requires the installed expression to evaluate `act_fn(gate_proj(x))` before `up_proj(x)`.
  - A source of the form `act_fn(up_proj(x)) * gate_proj(x)` would emit the same operator names, shapes and order.
  - `record_shapes` carries no tensor identity, so the data flow from linear 0 into `silu` is not observed. It too comes from source.
- **Source pin:** the binding rests on `_sparse_base_impl.py:517:DeepseekV2MLP.forward`, pinned by SHA-256 `86da9c56…3ccd` in `docs/coordination/WP-0059/inputs.json`. That installed file is not in the repository, and **I did not read its text**.

**Wording to adopt:** "the first projection, consumed by the activation" and "the second projection", observed; "gate" and "up", source-conditioned on the pinned file.

**Conservative but unreported.** Template failures become `unresolved site` (`bind_sites.py:43`). `project_ops.py:40` excludes an op with an identical interval from being its own parent, which can add a root and fail the template. Both choices are safe.

**Not visible to me.** The match rate (invocations matched out of 156 MLP and 24 router-QK ranges) and the dense/shared/routed split live in `source-invocations.jsonl.gz`, which I could not decompress. `operator-summary.json` does not stratify by subtype. Both should be reported before any routed-expert conclusion.

## 2. What do primary and scalar support, and what do they not?

**Subset property (derivation).** The core window is `C = [e+u+w, min(s+ℓ, f)+v)` (`intervals.py:87-90`). The two envelopes share ℓ, and primary has the larger u. Therefore C(primary) ⊆ C(scalar) pointwise, and so J(primary) ⊆ J(scalar).

The 100 µs rows are consistent with this. Gate, up and down residence in forward 201 is:

| Envelope | Gate | Up | Down |
| --- | --- | --- | --- |
| primary | 3.358 ms | 0.558 ms | 0.693 ms |
| scalar | 3.803 ms | 3.250 ms | 3.066 ms |

**Reproduction of handoff page 5 (my arithmetic).** At τ = 100 µs the per-forward J values reproduce page 5 to the microsecond:

| Envelope | MLP | Router-QK |
| --- | --- | --- |
| scalar | 18.611561 + 17.063047 = 35.674608 ms | 17.866181 + 17.683092 = 35.549273 ms |
| primary | 5.843368 + 4.421481 = 10.264849 ms | 1.669335 + 1.825345 = 3.494680 ms |

**What the two envelopes support:**
- **Primary:** an MLP residence ranking. `gate projection` is `dominant` in all 8 primary MLP rows (both forwards, horizons full/25/100/250). For example, at 100 µs in forward 201 its lower bound of 3.358 ms exceeds every other site's upper bound (largest is down at 1.800 ms). Router-QK has `input sanitize` dominant only at 25 µs in both forwards.
- **Scalar:** no dominant MLP or router site in any of the 16 rows. The gate, up and down intervals overlap. For example, at 100 µs in forward 202 they are [3.279, 9.648], [3.001, 9.370] and [2.819, 9.188] ms.

**Interpretation (conditional).**
- Primary keeps only the points that precede issue under every admissible clock. That is the long-gap stratum, which is concentrated before the first launch of each invocation.
- Gate's lead under primary is a statement about that stratum. Adding the scalar-only points erases it.
- Under the scalar assumption, gate, up and down are not separable on residence.
- Neither envelope identifies exclusive instruction cost. The chair's [0, J] bound and the protocol's ban on rank translation already say this. I agree with both.

**A related observation.** A sizeable share of J sits in `aten::mm` self time outside recorded API calls. In the primary forward-201 full core, that is 3.168 of 7.934 ms. This is host work inside a GEMM operator but not in a launch call.

## 3. Observer callback semantics vs `observer.py`

**Original observer (source reading, `wp55_observe.py:341-372`):**
- `_push` stamps `host_start_ns` (perf_counter_ns, which is QPC) *before* it constructs and enters `record_function`. After the Kineto range starts, it still runs `ent["rf"] = rf; self.stack.append(ent)`, then returns through `sys.monitoring`.
- On return, `_on_return → _pop → _close` runs callback code *before* `rf.__exit__` stamps the Kineto end. `host_end_ns` is stamped afterwards.

**`observer.py:24-29`** keeps only `[q0, kineto_start+ℓ)` and `(kineto_end+h, q1]` as guaranteed observer time, and rejects flagged or non-enclosing pairs. The projection shows no unqualified pairs. This matches the source.

**Consequence.** These brackets lie *outside* their own range. The MLP and router-QK target ranges contain no tagged child: their sites are untagged `nn.Linear`, the activation and inline RoPE ops. So the brackets can never intersect J for these targets.

`J_callback_ns = {"unclassified": J}` in all 48 rows is therefore **true by construction**. It is not evidence that observer cost inside J is small. The in-range callback tails described above fall in the `outside` (between-root) residence class. That class is large: under scalar, MLP full core in forward 201 has 6.879 of 22.934 ms there. Classify it as compatible with both observer and stock.

`J_observer_ns` is zero overlap with Kineto `overhead` and non-`wp55` annotations (`project_ops.py:25,32`). That is also uninformative about per-op RecordFunction and `record_shapes` cost, which happens inside operator spans.

## 4. Waits: does `ReadiedFromDPC` identify a causal actor?

**No. The control proves it.**

`wait_stacks.ps1:43-46` classifies the waker from the **ETW header** PID: own process → `same worker`, PID 4 → `system`, otherwise `other process`. It collects readier frames only when the header PID is the worker's own. When a thread is readied from a DPC, the header is whatever thread was interrupted on that CPU.

**Controlled wait** (`control-selection.json`: annotation `wp58/intentional`, source sleep 35 ms):
- **Duration:** a 35.3228 ms wait, which is 322.8 µs over the request (my arithmetic).
- **Wait:** `UserRequest`, `mode` "109".
- **Stack:** `ntdll!NtWaitForMultipleObjects ← kernelbase!WaitForMultipleObjectsEx ← WaitForMultipleObjects ← python312 … ← PyEval_EvalCode`.
- **Ready event:** `ReadiedFromDPC`, `Unwait`, header class **"other process"**, readier frames 0.
- **Latency:** 8.8 µs from ready to running.

The actual cause is the thread's own sleep timer expiring. The waker field names an unrelated process. So under `ReadiedFromDPC`, the field identifies DPC context only: a timer, a storage completion and a GPU-interrupt completion all look the same. Rename it to `interrupted_context` and stop reporting it as a waker.

The stack is consistent with CPython's Windows sleep (a waitable timer plus an interrupt event), which qualifies the wait-site *stack*. I did not read CPython source in this session.

**Three page signatures** (`waits.json`; all have wait reason `Executive`, `mode` "108", `ReadiedFromDPC`, `Unwait`, readier frames 0, and no possible API):

| Wait | Full enclosing scope | Duration | Ready→in | Readier header class | Blocking-stack module counts (180-frame cap) |
| --- | --- | ---: | ---: | --- | --- |
| P1 | mlp < moe < decoder_layer | 16.8479 ms | 15.2 µs | other process | unresolved 36, cublaslt64_13 5, cublas64_13 6, torch_cuda 7, torch_cpu 16, torch_python 2, python312 108 (cap reached; root not shown) |
| P2 | mlp < moe < decoder_layer | 20.3426 ms | 12.8 µs | other process | unresolved 36, torch_cpu 14, torch_python 2, python312 111, python 1, kernel32 1, ntdll 1 |
| P3 | router_qk < dash_decode < decoder_layer | 35.2471 ms | 11.9 µs | unresolved | unresolved 36, torch_python 4, python312 78, python 1, kernel32 1, ntdll 1 |

The three waits total 72.4376 ms (my arithmetic).

**Readings from the published evidence:**
- **The two stacks per wait are one witness.** In every case, including the control, the `out` blocking stack and the `in` stack have identical module counts and identical verified RVA sequences. TraceEvent's `BlockingStack` evidently returns the stack recorded on the next switch-in. Count it once, not as two independent witnesses.
- **No syscall stub.** In P2 and P3 the only ntdll and kernel32 frames are the root `RtlUserThreadStart`/`BaseThreadInitThunk`. In P1, ntdll and kernel32 are absent altogether, and the stack hit the 180-frame cap before reaching the root. The unresolved frames are those whose address lies in no process module. The control, by contrast, shows 13 unresolved frames above `ntdll!NtWaitForMultipleObjects`.
- **Inference (unverified):** the page waits were entered from cuBLASLt (P1), torch_cpu (P2) and torch_python (P3) code **without a syscall stub**. That points to an implicit kernel entry, such as a page fault, rather than an explicit wait API. Three conditions are unchecked:
  - that the 36 unresolved frames are kernel frames;
  - that they sit at the leaf (I infer this from the depth of the first verified frame);
  - that they are the same sequence in all three waits.
- **The `mode` field is unqualified.** The values 108 and 109 lie outside the documented 0/1 encoding. They could be a constant offset (control 109 = user mode, page 108 = kernel mode?), but there is only one control point. Do not report a wait mode until the decoder is qualified. A related robustness point: `wait_stacks.ps1:30` hard-codes ×100 (10 MHz QPC). That matches the recorded `qpc_hz`, but the factor should be read from the trace.

## Disagreements and the remaining question

**Disagreements with the frozen labels** (wording only; I have no numeric dispute):
- (a) Gate and up are source-conditioned ordinals.
- (b) Primary dominance is a property of a sub-population, not robust to scalar.
- (c) `J_callback = 0` is structural.
- (d) `waker_class` is non-causal under DPC.
- (e) The out and in stacks are one observation.
- (f) `mode` is unqualified.

**Relation to my /001.** The control qualifies two /001 premises. The wait site comes from the switch-in stack, and a DPC readier carries an unrelated header. It does not test /001's observer-dose or routed-expert claims.

**Remaining question.** Did these three Executive waits begin with a page fault or another implicit kernel entry, and which completion source readied them: timer, storage, GPU or other? Answering it needs no new capture. In the retained ETLX, the chair can:
1. resolve the 36 unresolved addresses to kernel image *modules* using the retained image-load records, and compare the sequences across P1–P3;
2. resolve each leaf user RVA to its `.pdata` function;
3. decode the ReadyThread stack's kernel frames for the three page events and the control, redacting user frames of the interrupted foreign thread. DPC frames from the timer, a storage miniport or the display driver would separate the readier classes.
4. If the session recorded page-fault, hard-fault or DPC events, join them on the waiting CPU and the readying CPU.

If the kernel frames are absent or unresolvable, the waker remains a missing observation.

## Verification

| Check | Result |
| --- | --- |
| Read the listed code, evidence, protocol, inputs and original observer | Done (source reading) |
| Per-forward J sums vs handoff page 5; control and page durations and latencies | Matched or computed by hand, as shown above |
| Dominance pattern across all 48 `operator-summary.json` rows | Enumerated by search |
| Ran `controls.py`, the replay or any join; decompressed `*.jsonl.gz`; verified hashes | **Not run** (no shell or interpreter) |
| Read installed `_sparse_base_impl.py` or CPython sleep source | **Not done**. Section 1 is source-conditioned on the chair's pin. |
| Commit or push | Not done; the chair publishes these bytes |

## Handoff

- **Next owner:** eld-coordinator. Adopt or reject the label changes (a)–(f) and the remaining-question decode before disposition.
- **Paths:** report `docs/agent-reports/eld-owner-probe/WP-0059/004_2026-12-08_review_eld-owner-probe.md`. Inspected `b7be1f38791997dc3f46ffc5b4b49ad59f8e38b1`.
- **Publication:** no deliverable SHA from this session. Remote confirmation is pending the chair's publication. /001 is unchanged.
