# WP-0064 independent source and runtime reconstruction

Author eld-owner-probe (claude-opus-5-5, fresh session). Blind initial pass, written before seeing any other WP-0064 work or the external routing calculation. Base `dbff4ff5474c26836fe2ae785ef710738ddb69bc`. Offline analysis of pinned source and archived records only.

## 1. Question and short answer

Could the resident worker finish an identical page earlier than the native path (A) by removing the host-visible routing read (B), by grouping or overlapping expert evaluation under a host route (C), or by both (D)?

The selected code performs one host read per MoE layer per forward. The archived two-forward window contains 22 reads and 132 routed expert calls made of 396 projections. Source and trace confirm both claimed counts independently.

The decisive observation is that the device queue was already empty when 21 of the 22 reads were issued, even at the worst admissible clock offset. The device was busy 7.7 to 8.0 ms per profiled forward, while the unprofiled page averaged 126.3 ms per decode token. The read therefore costs host time, not a drain of queued device work. B alone is bounded by that host time. Any gain for C or D would come from fewer host operations, not device concurrency. Exactness rests on four obligations derived below, and no grouped kernel is guaranteed to meet the per-expert bit-identity obligation.

## 2. Symbols and units

| Symbol | Meaning | Value |
|---|---|---|
| L | decoder layers | 12 |
| M | MoE layers (index 1 to 11) | 11 |
| E | routed experts per layer | 64 |
| k | experts per token | 6 |
| h | hidden width | 1280 |
| f, f_s | routed and shared expert width | 896, 1792 |
| b | bytes per bf16 value | 2 |
| F | decode forwards in the archived window | 2 |
| x | post-attention normalized hidden row, bf16, shape [1, h] | |
| S_j | expert in top-k slot j, j = 0..5 | |
| w_j | fp32 routing weight of slot j | |
| c_e | tokens routed to expert e in this forward | |

Times are in microseconds (µs) or milliseconds (ms). Bytes are exact integer products.

## 3. Selected path versus tempting unused paths

Pointers refer to `research/astra/sources/`. The worker loads the model in bf16 with `trust_remote_code` and moves it to CUDA (`workers/local_ocr/local_ocr/worker.py:151-159`). `infer_multi` reaches `_uocr_generate` through `infer` (`hf-modeling_unlimitedocr.py.txt:1110-1205`).

`_uocr_generate` runs one prefill and then one forward per generated token on a `DynamicCache`, without HF `generate()`. After each forward it applies `lm_head` to the last row, runs the n-gram and page-count guards, and takes `int(torch.argmax(logits))` (lines 1166-1195). Layer 0 uses a dense `DeepseekV2MLP` because `first_k_dense_replace = 1`. Layers 1 to 11 use `DeepseekV2MoE` (`hf-_sparse_base_impl.py.txt:3647-3655`). `DeepseekV2MoE.forward` (728-748) calls `MoEGate.forward` (553-657), then `moe_infer` (750-824) because `self.training` is false, then adds the shared expert. The DASH overlay `hf-modeling_deepseekv2.py.txt` patches attention only and never touches the MoE classes.

The following table lists paths that look relevant but do not execute in the qualified configuration.

| Path | Lines | Why it is not selected |
|---|---|---|
| Training expert loop with masks | 734-743 | `model.eval()` |
| Expert-parallel branch with four more `.cpu()` reads and all-to-all | 758-789 | `ep_size = 1` |
| `group_limited_greedy`, `noaux_tc`, sigmoid scoring | 562-620 | `topk_method = greedy`, `scoring_func = softmax`, `n_group = 1` |
| Renormalized top-k weights | 623-625 | `norm_topk_prob = false`, scale 1.0 |
| Auxiliary loss | 629-654 | inference |
| Temperature sampling | 1173-1174 | temperature 0.0 |
| DASH Triton gather attention | `hf-dash_attention.py.txt:1207-1217` | recorded label `triton_import_failed_dense_fallback` |

The Triton label matters beyond attention. A Triton MoE kernel would depend on the same unavailable import.

## 4. Native semantics, precision and kernel dispatch (A)

The gate casts both x and its weight matrix W_g [E, h] to fp32 on every call, computes fp32 logits with a cuBLAS gemv, applies fp32 softmax and takes `torch.topk(scores, k=6, sorted=False)`. The weights are multiplied by the routing scale 1.0, which still launches a kernel.

```
s   = softmax(W_g32 · x32)                    fp32, [E]
(w, S) = topk(s, 6, sorted=False)             slot order j is set by the topk kernel
c_e = sum_j [S_j = e]                          int64, [E]
```

`moe_infer` builds c by scatter and sum, sorts `topk_ids` with `argsort`, gathers the input rows, and then executes `tokens_per_expert.cpu().numpy()` at line 790. That is the only host read on the `ep_size = 1` path. The host then loops over e = 0..63 in ascending order and calls each expert with a nonzero count.

```
o_e = D_e( silu(G_e x) * (U_e x) )             bf16 out, fp32 accumulate in gemv
y   = bf16( reduce_sum_j ( fp32(o_{S_j}) * w_j ) )
z   = bf16( y + shared(x) )
h'  = bf16( r + z )                             r is the layer residual
```

The trace identifies the dispatch. All 132 routed and 22 shared calls launch cuBLAS `gemvx<int,int,bf16,bf16,bf16,float>`, an activation kernel, a second gemvx, a bf16 multiply and a third gemvx. All 22 gates launch two fp32 casts, an fp32 gemvx, `softmax_warp_forward`, `gatherTopK` and a scalar multiply. The combine launches a concatenation, `index_put`, an fp32 cast and multiply, an fp32 `reduce_kernel` sum and a bf16 cast. All 6974 device activities ran on stream 7, so A has no device concurrency.

### Dependency proof at batch one

For one token row, `topk` returns six distinct indices. Hence c_e is 0 or 1 and the sum of c is 6 in every decode forward. The argsort has no ties, so its permutation is unique. Each o_e depends only on x and the weights of expert e. The ascending evaluation order therefore cannot influence any value. The assignment `new_x[idxs] = outs` returns each output to its original top-k slot. The audit replays this dataflow symbolically for 2000 random selections and recovers slot order in all 2000 (check S1).

Two consequences follow. The read transfers expert identity, not a variable count. The host never needs a token count at batch one, only which six experts to address. Any alternative produces the same page bits only if it satisfies four obligations.

- O1. Identical S and w. This holds if the gate kernels are unchanged and their inputs are bit-identical.
- O2. Bit-identical o_e for each selected expert.
- O3. The same fp32 products, the same reduction order over slots j, and the same rounding points.
- O4. Unchanged shared expert and residual additions.

O1 is inductive. It holds at layer l only if O2 to O4 held at every earlier layer and token.

### Boundaries and counterexamples

Check S3 constructs eight logits in which two candidates for the sixth slot differ only through one hidden element. Moving one bf16 unit in the last place (2^-7 at 1.0) from one element to the other changes the selected set from {0,2,3,4,5,6} to {1,2,3,4,5,6}. Closeness of outputs therefore does not imply an identical reading. A one-ulp change in an expert output can swap a whole expert contribution in a later layer.

Check S2 sums six fp32 products of bf16 values and fp32 weights in all 720 orders. In 196 of 200 random vectors the sum depends on order, with up to 43 distinct results. O3 is a real constraint. The native reduction tree inside `reduce_kernel` is not visible in the record, so a replacement combine is exact only if it reuses that kernel on the same [1, 6, h] layout.

Ties in the gate scores are left to the `topk` kernel. B, C and D can all reuse the native gate unchanged, so tie handling is identical by construction whenever O1 holds.

## 5. Audit of the claimed 22 reads and 132 routed calls

Evidence comes from `docs/research/WP-0058/page/timeline.json.gz` (Kineto window, decode forwards 201 and 202, cache positions 480 and 481) and `docs/research/WP-0059/evidence/operators.json.gz` (22454 CPU operators of the same trace).

A routing read is defined as one `moe_infer` scope containing exactly one pageable device-to-host `cudaMemcpyAsync` and exactly one `cudaStreamSynchronize`. The audit finds 22 such scopes, 11 per forward, and 22 `aten::_to_copy` operators on an int64 vector of length 64 (512 bytes) inside them. Source predicts M × 1 × F = 11 × 1 × 2 = 22. Confirmed.

A routed call is defined as one `DeepseekV2MLP.forward` scope nested inside a `moe_infer` scope. The 156 MLP scopes split into 132 routed, 22 shared (inside `moe` but outside `moe_infer`) and 2 dense layer-0 calls. Every `moe_infer` contains exactly six. Source predicts M × k × F = 132. Confirmed.

The table classifies every linear projection in the window by input and weight shape.

| Projection | Shape | Count | Counted as routed |
|---|---|---|---|
| Routed gate and up | [1,1280]×[896,1280] bf16 | 264 | yes |
| Routed down | [1,896]×[1280,896] bf16 | 132 | yes |
| Shared gate, up, down | 1792 width | 66 | no |
| Router gate | [1,1280]×[64,1280] fp32 | 22 | no |
| Dense layer 0 | 6848 width | 6 | no |
| Attention q, k, v, o | [1280,1280] | 96 | no |
| DASH indexer | [128,1280] | 48 | no |
| lm_head | [129280,1280] | 2 | no |

All 396 routed projections lie inside routed scopes. The routed inputs are 2-D [1, 1280] while shared and dense inputs are 3-D [1, 1, 1280], which gives a second classification independent of scope nesting.

## 6. Timing observations and their definitions

All host values are Kineto host timestamps and include CUPTI overhead. Device values are CUPTI activity times.

Clock offset. Let d be the correction added to recorded device times. No device activity may start before its issuing call starts, which gives d ≥ −10.1 µs. No stream synchronization may return before earlier issued work ends, which gives d ≤ +4.8 µs. This bracket is my own derivation and is tighter than the WP-0058 bracket [−10.6, +104.2] µs.

Pending work at a read is the latest end of earlier issued device work minus the start of the read's copy call, floored at zero. It was zero for 21 of 22 reads at d = 0 and at d = +4.8 µs. One read in the second forward had 41.3 µs pending (46.1 µs at the worst offset).

| Quantity per read (n = 22) | Min | Median | Max | Sum |
|---|---|---|---|---|
| Host block, copy start to sync end | 62.7 | 67.1 | 118.7 | 1661.7 µs |
| Copy call duration | 54.2 | 58.8 | 109.8 | 1469.4 µs |
| Sync call duration | 5.8 | 7.1 | 10.1 | 161.1 µs |
| Device copy duration | 0.32 | 0.45 | 1.22 | 13.7 µs |
| Copy end to next device kernel | 184 | 198 | 1016 | 5990 µs |
| Whole `moe_infer` host scope | 4580 | 5195 | 8675 | 123511 µs |

The two forwards took 454.7 and 395.2 ms of host time with 3328 and 3352 launches, while the device was busy 7.98 and 7.67 ms. MoE scopes took 23.0% of forward host time. Routed calls used 1.90 ms of device time per forward. Each routed gemv took a median 8.42 µs for 2,293,760 weight bytes, an effective 272 GB/s. Each `moe_infer` launched 43 kernels, 5 per routed call.

The 22 routing reads were the only synchronizations inside the forwards. Each token boundary added one pinned argmax read and two pageable host-to-device copies, each followed by a stream synchronization. One argmax synchronization lasted 418.9 µs, consistent with queued logits work. Two device synchronizations at the window close come from closing instrumentation, since no native line synchronizes there. This refines my WP-0063 count of 12 drains per token to 14 stream synchronizations, the extra two following the argmax drain.

Caveats. One page, two adjacent forwards, a profiled window that ran roughly 3.4 times slower on the host than the unprofiled page mean. Profiling slows the host and biases the queue toward empty. The direction of the main conclusion survives this bias. Reversing it would need host issue per forward to fall from the 126.3 ms unprofiled mean to near the 8 ms of device work, a speedup of about 15 times. Grid sizes, register use and SM occupancy are absent from the record, so spatial co-residency of concurrent experts is unobservable.

## 7. Alternatives B, C and D

Movement and storage, all exact. One routed expert holds 3hf·b = 6,881,280 bytes. Six per layer move 41,287,680 bytes. Eleven layers move 454,164,480 bytes per token. All routed weights total 4,844,421,120 bytes. The read moves 512 bytes. Each expert output is 2,560 bytes. The recorded page peaked at 7,293,321,728 allocated bytes on a 16 GB card with compute capability 12.0 (recorded). Available headroom under display and other owners is unknown.

**B. Device-resident routing, sequential evaluation.** The host must still address six weight sets. cuBLAS gemvx takes its matrix pointer from the host, so B needs one of four mechanisms.

- B1. CUDA graph conditional nodes, 64 per layer, each running one captured expert. This can preserve kernel identity (O2). The device cost of 58 untaken branches per layer is unmeasured. The required graph capture also meets other blockers in the decode path, among them `DynamicCache` growth by concatenation, DASH block counts that grow with length, and host-side guards.
- B2. A pointer-array batched GEMM fed by a device kernel. It changes the kernel, so O2 is not guaranteed, and it is really a grouped design (D).
- B3. Evaluate all 64 experts and gather six. O2 holds if the same kernel is used. It moves 10.7 times the routed bytes, 4.84 GB per token, and launches 320 kernels per layer unbatched.
- B4. A custom gather-gemv kernel. Triton is not importable in the qualified environment, and no extension toolchain is recorded.

Bound. B in isolation can save at most the host cost of the read, the `.numpy()` conversion and the 64-step loop. In the profiled window the read itself accounted for 1.66 ms of 849.9 ms (0.2%). B cannot be isolated from its dispatch mechanism, whose own price may exceed this bound.

**C. Host route, grouped or concurrent evaluation.** Multi-stream concurrency adds event calls on a host that is already the bottleneck. The device was idle about 98% of each profiled forward and an estimated 94% of an unprofiled token (8 ms over 126.3 ms), so extra overlap has little to overlap. Grouping can remove launches. Thirty routed launches per layer could fall to about five, saving about 275 per forward or 8% (hypothesis). A grouped kernel needs pointer arrays or stacked weights. Stacking by copy adds 4.84 GB. Re-pointing each expert weight as a view into one stacked tensor adds no bytes but creates an aliasing obligation on parameter identity and loading. No grouped kernel is guaranteed to reproduce gemvx accumulation, so O2 stays open until a bit-identity test on expert outputs and tokens closes it.

**D. Both.** D removes the only intra-forward host synchronization, which is necessary but not sufficient for capturing a whole decode forward. Its benefit is the host overhead it removes, which is unmeasured. Its price includes O2 and the capture blockers listed under B1.

**A.** The reference. No change, and the only path whose page bits are known.

## 8. Predictions and falsifiers

- P1. B alone saves no more than the unprofiled host cost of 11 reads with their conversion and loop per token. This is refuted if an unprofiled run shows a non-empty queue at most reads or a saving above that bound.
- P2. Any gain for C scales with launches removed, not with device concurrency. This is refuted if multi-stream execution without fewer launches shortens the page.
- P3. Some grouped expert outputs differ in bits from gemvx outputs. This is refuted if a grouped kernel reproduces every o_e for captured inputs across a full page.
- Null result. The drain hypothesis, that reads stall queued device work, is refuted in this window for 21 of 22 reads.

## 9. Smallest discriminating observation

Run one unprofiled native page. Before each line-790 read, record a CUDA event and query it without blocking, and take host `perf_counter_ns` stamps around the read. For all 363 × 11 decode reads this gives pending state and host cost without CUPTI inflation. If summed read cost is far below 1% of page time with a mostly empty queue, B closes as a standalone feature and C or D must be judged by launch count and exactness. A frequently non-empty queue would reopen the drain model. This packet does not release the observation.

## 10. Limitations, failures and commands

Not done. No live inspection, GPU query, profiling, worker or model execution, and no view of other WP-0064 work. Conditional-node cost, grouped-kernel numerics, `torch._grouped_mm` support on compute capability 12.0 and allocator headroom remain unverified. Peak bandwidth is not stated because no record holds it.

Failures. My first audit draft required any copy inside `moe_infer` and matched zero reads, because each scope also holds three 6-element device-to-device copies. It now requires a device-to-host copy. INDEX.md and CURRENT.md differ from their pins at the reservation child because the reservation commit edited them. Both match at `8af6d7eb`.

```
python -B docs/research/WP-0064/claude/audit.py
```

Python 3.12.10, standard library only, about 1.3 s, writes nothing. It verifies 20 pinned blob IDs, recomputes the source predictions, all trace counts and timings above, the movement arithmetic, and synthetic checks S1 to S3, and ends with ten true verdicts.
